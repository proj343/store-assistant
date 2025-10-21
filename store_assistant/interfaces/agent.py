"""Conversation agent implementation."""

import warnings

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory

warnings.filterwarnings("ignore", category=DeprecationWarning, module="langchain.*")

from .tools import ToolFactory
from .prompts import AGENT_PROMPT_TEMPLATE
from ..infrastructure.config import Config
from ..infrastructure.logging import TraceLogger


class ConversationAgent:
    """Manages the conversational agent lifecycle."""
    
    def __init__(
        self,
        config: Config,
        tool_factory: ToolFactory,
        logger: TraceLogger,
    ):
        """
        Initialize conversation agent.
        
        Args:
            config: Application configuration
            tool_factory: Factory for creating tools
            logger: Trace logger
        """
        self.config = config
        self.tool_factory = tool_factory
        self.logger = logger
        
        # Initialize LLM and memory
        self.llm = ChatOpenAI(
            model=config.llm_model,
            temperature=config.llm_temperature,
            api_key=config.openai_api_key
        )
        
        # Suppress deprecation warning for ConversationBufferMemory
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            self.memory = ConversationBufferMemory(memory_key="chat_history")
        
        self.tools = tool_factory.create_tools(self.llm, self.memory)
        
        prompt = PromptTemplate.from_template(AGENT_PROMPT_TEMPLATE)
        agent = create_react_agent(self.llm, self.tools, prompt)
        
        self.executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=False,
            handle_parsing_errors="Check your output and make sure it conforms to the required format.",
            max_iterations=config.max_iterations,
            max_execution_time=None,
        )
    
    def process_input(self, user_input: str) -> str:
        """
        Process user input and return agent response.
        
        Args:
            user_input: User's message
            
        Returns:
            Agent's response
        """
        self.logger.log(f"USER_INPUT: {user_input}")
        
        try:
            response = self.executor.invoke({"input": user_input})
            output = response.get("output", "Sorry, I encountered an issue.")
            
            self.logger.log(f"AGENT_OUTPUT_RAW: {output}")
            
            # Extract final answer if present
            final_output = output
            if "Final Answer:" in output:
                final_output = output.split("Final Answer:", 1)[-1].strip()
            
            self.logger.log(f"AGENT_OUTPUT: {final_output}")
            
            return final_output
            
        except Exception as e:
            error_msg = f"Error processing input: {e}"
            self.logger.log(f"AGENT_ERROR: {error_msg}")
            return "Sorry, I encountered an unexpected error. Please try again."
    
    def is_session_ended(self, output: str) -> bool:
        """
        Check if the session has ended based on output.
        
        Args:
            output: Agent output
            
        Returns:
            True if session ended, False otherwise
        """
        end_markers = [
            "FINAL_SESSION_END",
            "SESSION_ENDED",
            "Goodbye",
            "goodbye"
        ]
        
        return any(marker in output for marker in end_markers) or output.lower().startswith("goodbye")
    
    def is_off_topic_response(self, output: str) -> bool:
        """
        Check if the agent detected off-topic conversation.
        
        Args:
            output: Agent output
            
        Returns:
            True if off-topic detected, False otherwise
        """
        off_topic_keywords = [
            "i can only help with store information",
            "that seems unrelated",
            "not about stores",
        ]
        
        return any(keyword in output.lower() for keyword in off_topic_keywords)

