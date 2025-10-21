# Store Assistant

A professionally architected LLM-powered store information management system built with clean architecture principles, SOLID design patterns, and comprehensive testing.

## Overview

Store Assistant is a command-line application that uses LangChain and OpenAI to provide a conversational interface for managing store records (name + phone numbers). The application demonstrates enterprise-grade software design with proper separation of concerns, dependency injection, and testability.

## Features

- **Store Management**: Save and retrieve store information (name + phone number)
- **Security**: Passphrase-protected retrieval of store data
- **Conversation Summarization**: Automatic summarization of conversations at session end
- **Clean Architecture**: Layered design with clear boundaries and dependencies
- **Comprehensive Testing**: Full test coverage with unit and integration tests
- **Extensibility**: Easy to extend with new features and storage backends

## Architecture

The application follows Clean Architecture principles with four distinct layers:

```
store_assistant/
├── domain/              # Core business entities and rules
│   ├── models.py        # Store, Summary entities
│   └── validators.py    # Validation logic
├── infrastructure/      # External concerns (DB, logging, config)
│   ├── config.py        # Configuration management
│   ├── logging.py       # Trace logging
│   └── repositories.py  # Data persistence
├── application/         # Business logic and use cases
│   ├── services.py      # StoreService, SummaryService
│   └── memory.py        # StoreMemoryService
└── interfaces/          # External interfaces (LLM tools, agent)
    ├── tools.py         # LangChain tool implementations
    ├── prompts.py       # Agent prompt templates
    └── agent.py         # Conversation agent
```

### Design Principles Applied

- **SOLID Principles**: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **Dependency Injection**: All dependencies are injected, not hard-coded
- **Repository Pattern**: Data access abstracted behind repository interfaces
- **Service Layer Pattern**: Business logic separated from infrastructure
- **Factory Pattern**: Tool creation centralized in ToolFactory
- **Immutable Entities**: Domain models are immutable dataclasses
- **Protocol-Based Design**: Using Python Protocols for loose coupling

### Key Improvements Over Previous Version

1. **No Global Variables**: Everything is properly scoped and injected
2. **Testability**: All components can be tested in isolation
3. **Extensibility**: Easy to add new features (e.g., database backends)
4. **Maintainability**: Clear structure makes code easy to understand and modify
5. **Type Safety**: Proper type hints throughout
6. **Error Handling**: Custom exceptions with clear error messages
7. **Configuration**: Centralized and environment-based configuration
8. **Logging**: Structured logging with proper abstraction

## Prerequisites

- Python 3.8+
- OpenAI API key
- Virtual environment (recommended)

## Installation

1. **Clone or download the project**:
   ```bash
   cd Store_Assistant
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
SECRET_PASSPHRASE=opensesame
DB_FILE=store_db.json
TRACE_FILE=trace.log
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0
MAX_ITERATIONS=15
MAX_OFF_TOPIC_ATTEMPTS=3
SUMMARIZATION_TIMEOUT=15
```

### Configuration Options

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `SECRET_PASSPHRASE`: Passphrase for retrieving store data (default: "opensesame")
- `DB_FILE`: Path to JSON database file (default: "store_db.json")
- `TRACE_FILE`: Path to trace log file (default: "trace.log")
- `LLM_MODEL`: OpenAI model to use (default: "gpt-4o-mini")
- `LLM_TEMPERATURE`: LLM temperature setting (default: 0)
- `MAX_ITERATIONS`: Maximum agent iterations (default: 15)
- `MAX_OFF_TOPIC_ATTEMPTS`: Max off-topic attempts before ending (default: 3)
- `SUMMARIZATION_TIMEOUT`: Timeout for summarization in seconds (default: 15)

## Usage

Run the assistant:

```bash
python main.py
```

### Example Interactions

**Save a store**:
```
You: Save a new store called Corner Market with phone (123)456-7890
Assistant: Success! Saved 'Corner Market' with phone number (123)456-7890.
```

**Retrieve a store**:
```
You: What's the phone number for Corner Market?
Assistant: For security, please provide the secret passphrase.
You: opensesame
Assistant: The phone number for 'Corner Market' is (123)456-7890.
```

**End conversation**:
```
You: I'm done, goodbye
Assistant: Goodbye! Here is a summary of our conversation:
[Summary text...]
```

### Phone Number Format

Phone numbers must match the format: `(123)456-7890` or `(123) 456-7890`

### Store Name Format

Store names can contain:
- Letters (A-Z, a-z)
- Numbers (0-9)
- Spaces
- Apostrophes (')
- Periods (.)
- Hyphens (-)
- Ampersands (&)

## Testing

The project includes comprehensive test coverage with 84 tests organized by architectural layer.

### Run All Tests

```bash
pytest tests/ -v
```

### Run Tests by Layer

**Domain Layer Tests**:
```bash
pytest tests/test_domain/ -v
```

**Infrastructure Tests**:
```bash
pytest tests/test_infrastructure/ -v
```

**Application Layer Tests**:
```bash
pytest tests/test_application/ -v
```

**Interface Layer Tests**:
```bash
pytest tests/test_interfaces/ -v
```

**Integration Tests**:
```bash
pytest tests/test_integration/ -v
# Or by marker:
pytest tests/ -v -m integration
```

### Test Coverage

Generate coverage report:

```bash
pytest tests/ --cov=store_assistant --cov-report=html
```

Open `htmlcov/index.html` to view the coverage report.

For more details on testing, see `tests/README.md`.

## Project Structure

```
Store_Assistant/
├── store_assistant/              # Main application package
│   ├── __init__.py
│   ├── domain/                   # Domain layer
│   │   ├── __init__.py
│   │   ├── models.py             # Store, Summary entities
│   │   └── validators.py         # PhoneValidator, StoreNameValidator
│   ├── infrastructure/           # Infrastructure layer
│   │   ├── __init__.py
│   │   ├── config.py             # Configuration management
│   │   ├── logging.py            # TraceLogger implementations
│   │   └── repositories.py       # JsonStoreRepository
│   ├── application/              # Application layer
│   │   ├── __init__.py
│   │   ├── services.py           # StoreService, SummaryService
│   │   └── memory.py             # StoreMemoryService
│   └── interfaces/               # Interface layer
│       ├── __init__.py
│       ├── tools.py              # ToolFactory, LangChain tools
│       ├── prompts.py            # Agent prompt templates
│       └── agent.py              # ConversationAgent
├── tests/                        # Test package
│   ├── conftest.py               # Shared test fixtures
│   ├── README.md                 # Test documentation
│   ├── test_domain/              # Domain layer tests (14 tests)
│   ├── test_infrastructure/      # Infrastructure tests (16 tests)
│   ├── test_application/         # Application tests (17 tests)
│   ├── test_interfaces/          # Interface tests (33 tests)
│   └── test_integration/         # Integration tests (4 tests)
├── main.py                       # Application entry point
├── requirements.txt              # Python dependencies
├── .env                          # Environment configuration
├── store_db.json                 # JSON database (created at runtime)
├── trace.log                     # Trace log (created at runtime)
└── README.md                     # This file
```

## Data Storage

### store_db.json

Stores saved stores and conversation summaries:

```json
{
  "stores": [
    {
      "name": "Corner Market",
      "phone": "(123)456-7890"
    }
  ],
  "summaries": [
    {
      "timestamp": "2025-10-17T12:00:00",
      "summary": "The user saved a store..."
    }
  ]
}
```

### trace.log

Append-only trace log for debugging:

```
2025-10-17T12:00:00 - USER_INPUT: Save a store called Test
2025-10-17T12:00:01 - TOOL: save_store invoked with input: {...}
2025-10-17T12:00:02 - TOOL_RESULT: Success! Saved 'Test'
```

## Extending the Application

### Adding a New Storage Backend

1. Create a new repository class implementing the repository protocols:

```python
from store_assistant.infrastructure.repositories import StoreRepository

class PostgresStoreRepository:
    def save_store(self, store: Store) -> None:
        # Implementation
        pass
    
    def find_store_by_name(self, name: str) -> Optional[Store]:
        # Implementation
        pass
    
    # ... other methods
```

2. Update `main.py` to use the new repository:

```python
# repository = JsonStoreRepository(config.db_file)
repository = PostgresStoreRepository(config.db_connection_string)
```

### Adding a New Tool

1. Add the tool implementation to `ToolFactory`:

```python
def _my_new_tool_impl(self, tool_input_str: str) -> str:
    # Tool implementation
    pass
```

2. Add the tool to the `create_tools` method:

```python
Tool(
    name="my_new_tool",
    func=self._my_new_tool_impl,
    description="Description of what this tool does"
)
```

### Adding a New Validator

1. Create a new validator in `domain/validators.py`:

```python
class EmailValidator:
    EMAIL_PATTERN = re.compile(r'^[\w\.-]+@[\w\.-]+\.\w+$')
    
    def validate(self, email: str) -> str:
        if not self.EMAIL_PATTERN.match(email):
            raise InvalidEmailError(email)
        return email
```

2. Use it in your service:

```python
def __init__(self, ..., email_validator: EmailValidator):
    self.email_validator = email_validator
```

## Error Handling

The application uses custom exceptions for clear error reporting:

- `StoreNotFoundError`: Store doesn't exist
- `DuplicateStoreError`: Store already exists
- `InvalidPhoneFormatError`: Invalid phone number format
- `InvalidStoreNameError`: Invalid store name

All errors are logged to the trace file for debugging.

## Development

### Code Style

The project follows PEP 8 and uses type hints throughout.

### Running Linters

```bash
# Type checking
mypy store_assistant/

# Code style
flake8 store_assistant/
black store_assistant/
```

### Adding Dependencies

```bash
pip install package_name
pip freeze > requirements.txt
```

## Troubleshooting

### Common Issues

**Issue**: `ModuleNotFoundError: No module named 'store_assistant'`
- **Solution**: Make sure you're in the project root directory and the virtual environment is activated

**Issue**: OpenAI API errors
- **Solution**: Check that your `OPENAI_API_KEY` is valid and you have API credits

**Issue**: JSON decode errors
- **Solution**: Check that `store_db.json` is valid JSON or delete it to start fresh

**Issue**: Permission errors on trace.log
- **Solution**: Ensure the application has write permissions in the directory

## Verification

To verify your installation is working correctly, run the test suite:

```bash
# Quick verification (quiet mode)
pytest tests/ -q

# Detailed verification
pytest tests/ -v

# Verify specific layer
pytest tests/test_domain/ -v
```

All 84 tests should pass, confirming everything is set up properly.

## Contributing

When contributing to this project:

1. Follow the existing architecture and patterns
2. Write tests for new features
3. Update documentation
4. Ensure all tests pass
5. Follow SOLID principles

## License

This project is provided as-is for educational purposes.

## Version History

### v2.0.0 (Current)
- Complete architectural refactoring
- Clean architecture with layered design
- SOLID principles applied throughout
- Comprehensive test coverage
- Improved extensibility and maintainability
- No code smells

### v1.0.0
- Initial monolithic implementation
- Basic functionality working
- Limited testability and extensibility
