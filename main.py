"""Main entry point for Store Assistant application."""

from store_assistant.infrastructure.config import Config
from store_assistant.infrastructure.repositories import JsonStoreRepository
from store_assistant.infrastructure.logging import FileTraceLogger
from store_assistant.application.services import StoreService, SummaryService
from store_assistant.application.memory import StoreMemoryService
from store_assistant.interfaces.tools import ToolFactory
from store_assistant.interfaces.agent import ConversationAgent


def main():
    """Main function to initialize and run the conversational agent."""
    print("--- LLM Store Assistant ---")
    print("Initializing agent...\n")
    
    # Load configuration
    config = Config.from_env()
    
    # Initialize infrastructure
    repository = JsonStoreRepository(config.db_file)
    logger = FileTraceLogger(config.trace_file)
    
    # Initialize services
    store_service = StoreService(repository, logger)
    summary_service = SummaryService(repository, logger)
    memory_service = StoreMemoryService()
    
    # Initialize tool factory
    tool_factory = ToolFactory(
        store_service,
        summary_service,
        memory_service,
        logger,
        config
    )
    
    # Initialize agent
    agent = ConversationAgent(config, tool_factory, logger)
    
    print("Hello! I can help you save and retrieve store information. How can I assist you today?")
    print("(Type 'exit' or 'quit' at any time to end the session manually.)\n")
    
    # Main conversation loop
    session_active = True
    off_topic_counter = 0
    
    while session_active:
        try:
            user_input = input("You: ").strip()
            
            # Manual developer exit
            if user_input.lower() in {"exit", "quit"}:
                print("\nAssistant: Goodbye!")
                print("\033[94m--- Session Ended ---\033[0m\n")
                logger.log("AGENT_OUTPUT: Developer manual exit.")
                break
            
            if not user_input:
                continue
            
            # Process input with agent
            output = agent.process_input(user_input)
            
            # Check for session end
            if agent.is_session_ended(output):
                print(f"Assistant: {output}")
                print("\033[94m--- Session Ended ---\033[0m\n")
                logger.log(f"AGENT_OUTPUT_FINAL: {output}")
                break
            
            # Check for off-topic behavior
            if agent.is_off_topic_response(output):
                off_topic_counter += 1
                logger.log(f"OFF_TOPIC_DETECTED: count={off_topic_counter}")
                
                if off_topic_counter >= config.max_off_topic_attempts:
                    print("Assistant: It seems our discussion has gone off-topic several times. Let's end the session here.")
                    print("\033[94m--- Session Ended ---\033[0m\n")
                    logger.log("AGENT_OUTPUT_FINAL: Terminated due to repeated off-topic input.")
                    break
            
            print(f"Assistant: {output}")
            
        except KeyboardInterrupt:
            print("\n\nAssistant: Session interrupted by user. Goodbye!")
            print("\033[94m--- Session Ended ---\033[0m\n")
            logger.log("AGENT_OUTPUT: Session interrupted (Ctrl+C)")
            break
        
        except Exception as e:
            print(f"Assistant: An unexpected error occurred: {e}")
            logger.log(f"MAIN_ERROR: {e}")
            print("Please try again or type 'exit' to quit.")


if __name__ == "__main__":
    main()

