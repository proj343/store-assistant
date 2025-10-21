"""LangChain tool implementations."""

import json
import concurrent.futures
from typing import List, Optional

from langchain.tools import Tool
from langchain.memory import ConversationBufferMemory
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

from ..application.services import StoreService, SummaryService
from ..application.memory import StoreMemoryService
from ..domain.models import (
    DuplicateStoreError,
    InvalidPhoneFormatError,
    InvalidStoreNameError,
    StoreNotFoundError,
)
from ..infrastructure.logging import TraceLogger
from ..infrastructure.config import Config


class ToolFactory:
    """Factory for creating LangChain tools."""
    
    def __init__(
        self,
        store_service: StoreService,
        summary_service: SummaryService,
        memory_service: StoreMemoryService,
        logger: TraceLogger,
        config: Config,
    ):
        """
        Initialize tool factory.
        
        Args:
            store_service: Store service
            summary_service: Summary service
            memory_service: Memory service
            logger: Trace logger
            config: Application configuration
        """
        self.store_service = store_service
        self.summary_service = summary_service
        self.memory_service = memory_service
        self.logger = logger
        self.config = config
    
    def _sanitize_json_input(self, input_str: str) -> str:
        """Remove extra quotes that LLM sometimes adds."""
        if isinstance(input_str, str) and input_str.startswith("'") and input_str.endswith("'"):
            return input_str[1:-1]
        return input_str
    
    def _save_store_impl(self, tool_input_str: str) -> str:
        """Implementation of save_store tool."""
        self.logger.log(f"TOOL: save_store invoked with input: {tool_input_str}")
        
        sanitized = self._sanitize_json_input(tool_input_str)
        
        try:
            data = json.loads(sanitized)
            
            store_name = data.get('store_name')
            if not store_name:
                store_name = self.memory_service.recall()
                if store_name:
                    data['store_name'] = store_name
                    self.logger.log(f"TOOL_INFO: Retrieved '{store_name}' from memory")
            
            if not store_name:
                return "Error: Store name is required"
            
            phone = data.get('phone')
            if not phone:
                return "Error: Phone number is required"
            
            self.memory_service.remember(store_name)
            
            store = self.store_service.create_store(store_name, phone)
            
            result = f"Success! Saved '{store.name}' with phone number {store.phone}."
            self.logger.log(f"TOOL_RESULT: {result}")
            return result
            
        except json.JSONDecodeError as e:
            error = f"Input error: Invalid JSON - {e}"
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
        
        except InvalidStoreNameError as e:
            try:
                data = json.loads(sanitized)
                if data.get('store_name'):
                    self.memory_service.remember(data['store_name'])
            except Exception:
                pass
            
            error = f"Error: {e.reason}"
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
        
        except InvalidPhoneFormatError as e:
            error = "Incorrect phone number format. Expected format: (123)456-7890."
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
        
        except DuplicateStoreError as e:
            error = f"Error: A store named '{e.store_name}' already exists."
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
        
        except Exception as e:
            error = f"Unexpected error: {e}"
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
    
    def _retrieve_store_impl(self, tool_input_str: str, conversation_memory: ConversationBufferMemory) -> str:
        """Implementation of retrieve_store tool."""
        self.logger.log(f"TOOL: retrieve_store invoked with input: {tool_input_str}")
        
        sanitized = self._sanitize_json_input(tool_input_str)
        
        try:
            data = json.loads(sanitized)
            
            store_name = data.get('store_name')
            if not store_name:
                store_name = self.memory_service.recall()
                if store_name:
                    data['store_name'] = store_name
                    self.logger.log(f"TOOL_INFO: Retrieved '{store_name}' from memory")
            
            if not store_name:
                return "Error: Store name is required"
            
            self.memory_service.remember(store_name)
            
            passphrase = data.get('passphrase')
            
            if not passphrase:
                self.logger.log(f"TOOL_RESULT: Passphrase required for '{store_name}'")
                return "ERROR_NEEDS_PASSPHRASE: Security required. Please ask the user for the secret passphrase before using this tool again."
            
            if passphrase != self.config.secret_passphrase:
                self.logger.log("TOOL_ERROR: Incorrect passphrase")
                return "Error: Incorrect passphrase."
            
            store = self.store_service.get_store(store_name)
            
            conversation_memory.save_context(
                {"input": f"store_name={store_name}"},
                {"output": f"phone={store.phone}"}
            )
            
            result = f"The phone number for '{store.name}' is {store.phone}."
            self.logger.log(f"TOOL_RESULT: {result}")
            return result
            
        except json.JSONDecodeError as e:
            error = f"Input error: Invalid JSON - {e}"
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
        
        except StoreNotFoundError as e:
            error = f"Error: Could not find a store named '{e.store_name}'."
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
        
        except Exception as e:
            error = f"Unexpected error: {e}"
            self.logger.log(f"TOOL_ERROR: {error}")
            return error
    
    def _end_conversation_impl(
        self,
        llm: ChatOpenAI,
        memory: ConversationBufferMemory,
        tool_input_str: Optional[str] = None
    ) -> str:
        """Implementation of end_conversation tool."""
        self.logger.log("TOOL: end_conversation invoked")
        
        conversation_history = getattr(memory, "buffer", None)
        
        if not conversation_history or not conversation_history.strip():
            self.logger.log("TOOL_INFO: No conversation history to summarize")
            return "FINAL_SESSION_END: Goodbye! There was no history to summarize."
        
        if "FINAL_SESSION_END" in conversation_history:
            self.logger.log("TOOL_WARNING: Conversation already summarized")
            return "FINAL_SESSION_END: Goodbye! (Summary already generated earlier.)"
        
        summary_prompt = PromptTemplate.from_template(
            "Provide a short, professional one-paragraph summary of this conversation:\n\n{history}"
        )
        summarization_chain = summary_prompt | llm
        
        def run_summary():
            return summarization_chain.invoke({"history": conversation_history})
        
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(run_summary)
                summary_response = future.result(timeout=self.config.summarization_timeout)
            
            summary = getattr(summary_response, "content", None) or str(summary_response)
            
            self.summary_service.save_summary(summary)
            
            self.logger.log("TOOL_RESULT: Summary saved, conversation ended")
            return f"FINAL_SESSION_END: Goodbye! Here is a summary of our conversation:\n{summary}"
            
        except concurrent.futures.TimeoutError:
            self.logger.log("TOOL_ERROR: Summarization timed out")
            return "FINAL_SESSION_END: Goodbye! (Summary skipped due to timeout.)"
        
        except Exception as e:
            self.logger.log(f"TOOL_ERROR: Summarization failed: {e}")
            return "FINAL_SESSION_END: Goodbye! (Error while summarizing.)"
    
    def create_tools(self, llm: ChatOpenAI, conversation_memory: ConversationBufferMemory) -> List[Tool]:
        """
        Create LangChain tools.
        
        Args:
            llm: ChatOpenAI instance for summarization
            conversation_memory: ConversationBufferMemory instance
            
        Returns:
            List of LangChain tools
        """
        return [
            Tool(
                name="save_store",
                func=self._save_store_impl,
                description="Use this to save a new store. The input must be a JSON string with keys 'store_name' and 'phone'."
            ),
            Tool(
                name="retrieve_store",
                func=lambda x: self._retrieve_store_impl(x, conversation_memory),
                description="Looks up a store's phone number by name. Input is a JSON string with 'store_name'. If the tool returns an error about a passphrase, you must ask the user for it and call this tool again, including the 'passphrase' in the JSON."
            ),
            Tool(
                name="end_conversation",
                func=lambda x: self._end_conversation_impl(llm, conversation_memory, x),
                description="Use this when the user indicates they are finished (e.g., 'I'm done', 'goodbye'). The input should be an empty JSON object string: '{}'."
            )
        ]

