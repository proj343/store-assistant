# Architecture Documentation

## Overview

Store Assistant follows **Clean Architecture** principles with clear separation of concerns across four layers. Dependencies flow inward: outer layers depend on inner layers, but inner layers never depend on outer layers.

```
┌─────────────────────────────────────────────────────────┐
│                     Interfaces Layer                    │
│  (LangChain tools, Agent, External APIs)                │
│                    tools.py, agent.py                   │
└───────────────────────┬─────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────┐
│                   Application Layer                     │
│      (Business Logic, Use Cases, Services)              │
│              services.py, memory.py                     │
└───────────────────────┬─────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────┐
│                 Infrastructure Layer                    │
│  (External Concerns: DB, Logging, Config)               │
│     repositories.py, logging.py, config.py              │
└───────────────────────┬─────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────┐
│                     Domain Layer                        │
│     (Core Business Entities and Rules)                  │
│              models.py, validators.py                   │
└─────────────────────────────────────────────────────────┘
```

## Layer Responsibilities

### Domain Layer (`domain/`)

**Purpose**: Contains the core business entities and rules. This is the heart of the application.

**Components**:
- `models.py`: Core entities (Store, Summary)
- `validators.py`: Validation rules (PhoneValidator, StoreNameValidator)

**Characteristics**:
- No dependencies on other layers
- Pure Python - no frameworks
- Immutable entities (dataclasses with `frozen=True`)
- Custom exceptions for domain errors
- Contains all business rules

**Example**:
```python
@dataclass(frozen=True)
class Store:
    name: str
    phone: str
    
    def matches_name(self, name: str) -> bool:
        return self.name.lower() == name.lower()
```

### Infrastructure Layer (`infrastructure/`)

**Purpose**: Handles external concerns like data persistence, logging, and configuration.

**Components**:
- `repositories.py`: Data persistence (JsonStoreRepository)
- `logging.py`: Trace logging (FileTraceLogger)
- `config.py`: Configuration management

**Characteristics**:
- Depends only on domain layer
- Implements protocols/interfaces
- Handles I/O operations
- Can be easily swapped (e.g., JSON → PostgreSQL)

**Example**:
```python
class JsonStoreRepository:
    def save_store(self, store: Store) -> None:
        # Saves to JSON file
        pass
```

### Application Layer (`application/`)

**Purpose**: Contains business logic and orchestrates domain objects.

**Components**:
- `services.py`: Business logic (StoreService, SummaryService)
- `memory.py`: Conversation context (StoreMemoryService)

**Characteristics**:
- Depends on domain and infrastructure layers
- Orchestrates use cases
- Validates inputs using domain validators
- Delegates persistence to repositories
- Returns domain entities

**Example**:
```python
class StoreService:
    def create_store(self, name: str, phone: str) -> Store:
        validated_name = self.name_validator.validate(name)
        validated_phone = self.phone_validator.validate(phone)
        store = Store(name=validated_name, phone=validated_phone)
        self.repository.save_store(store)
        return store
```

### Interfaces Layer (`interfaces/`)

**Purpose**: Handles external interfaces like LLM tools and agent.

**Components**:
- `tools.py`: LangChain tool implementations (ToolFactory)
- `agent.py`: Conversation agent (ConversationAgent)

**Characteristics**:
- Depends on all other layers
- Adapts external frameworks (LangChain)
- Handles user input/output
- Coordinates application services
- Can be replaced with different interfaces (CLI, Web, API)

**Example**:
```python
class ToolFactory:
    def _save_store_impl(self, tool_input_str: str) -> str:
        data = json.loads(tool_input_str)
        store = self.store_service.create_store(
            data['store_name'],
            data['phone']
        )
        return f"Success! Saved '{store.name}'"
```

## Design Patterns

### 1. Repository Pattern

**Purpose**: Abstracts data access logic.

**Implementation**:
```python
class StoreRepository(Protocol):
    def save(self, store: Store) -> None: ...
    def find_by_name(self, name: str) -> Optional[Store]: ...
```

**Benefits**:
- Decouples business logic from data storage
- Easy to switch storage backends
- Facilitates testing with mock repositories

### 2. Service Layer Pattern

**Purpose**: Encapsulates business logic.

**Implementation**:
```python
class StoreService:
    def __init__(self, repository, logger, validators):
        self.repository = repository
        self.logger = logger
        # ...
    
    def create_store(self, name, phone):
        # Business logic here
```

**Benefits**:
- Single location for business rules
- Reusable across different interfaces
- Easy to test

### 3. Factory Pattern

**Purpose**: Centralizes object creation.

**Implementation**:
```python
class ToolFactory:
    def create_tools(self, llm, memory):
        return [
            Tool(name="save_store", func=self._save_store_impl),
            Tool(name="retrieve_store", func=self._retrieve_store_impl),
            # ...
        ]
```

**Benefits**:
- Centralizes tool creation logic
- Easier to add new tools
- Handles dependency injection

### 4. Dependency Injection

**Purpose**: Injects dependencies instead of creating them.

**Implementation**:
```python
# main.py
repository = JsonStoreRepository(config.db_file)
logger = FileTraceLogger(config.trace_file)
store_service = StoreService(repository, logger)
```

**Benefits**:
- Loose coupling
- Easy to test with mocks
- Easy to swap implementations

### 5. Protocol-Based Design

**Purpose**: Define interfaces using Python Protocols.

**Implementation**:
```python
class TraceLogger(Protocol):
    def log(self, message: str) -> None: ...

class FileTraceLogger:
    def log(self, message: str) -> None:
        # Implementation
```

**Benefits**:
- Loose coupling without inheritance
- Duck typing with type safety
- Easy to create alternative implementations

## SOLID Principles

### Single Responsibility Principle (SRP)

Each class has one reason to change:
- `Store`: Represents a store entity
- `JsonStoreRepository`: Handles JSON persistence
- `StoreService`: Manages store business logic
- `ToolFactory`: Creates LangChain tools

### Open/Closed Principle (OCP)

Open for extension, closed for modification:
- New storage backends can be added without modifying existing code
- New validators can be added by creating new validator classes
- New tools can be added in ToolFactory without changing existing tools

### Liskov Substitution Principle (LSP)

Subtypes must be substitutable for their base types:
- Any implementation of `StoreRepository` protocol can replace `JsonStoreRepository`
- Any implementation of `TraceLogger` protocol can replace `FileTraceLogger`

### Interface Segregation Principle (ISP)

Clients shouldn't depend on interfaces they don't use:
- Separate protocols for `StoreRepository` and `SummaryRepository`
- `StoreService` only depends on store-related operations
- `SummaryService` only depends on summary-related operations

### Dependency Inversion Principle (DIP)

Depend on abstractions, not concretions:
- Services depend on repository protocols, not concrete implementations
- High-level modules (application) don't depend on low-level modules (infrastructure)
- Both depend on abstractions (domain)

## Data Flow

### Saving a Store

```
User Input → Agent → ToolFactory → StoreService → Validator
                                         ↓
                                   Store Entity
                                         ↓
                                   Repository → JSON File
```

1. User provides input to agent
2. Agent parses and calls appropriate tool
3. ToolFactory delegates to StoreService
4. StoreService validates input
5. StoreService creates Store entity
6. Repository persists Store to JSON

### Retrieving a Store

```
User Input → Agent → ToolFactory → Check Passphrase
                                         ↓
                                   StoreService → Repository → JSON File
                                         ↓
                                   Store Entity → Format Response
```

1. User requests store information
2. Agent prompts for passphrase if needed
3. ToolFactory validates passphrase
4. StoreService retrieves from repository
5. Repository reads from JSON file
6. Response formatted and returned to user

## Testing Strategy

### Unit Tests

Test individual components in isolation:
- Domain models and validators
- Services with mocked repositories
- Repositories with temporary files

### Integration Tests

Test components working together:
- Tools with real services
- Agent with real tools
- End-to-end flows

### Test Fixtures

Centralized test fixtures for consistency:
```python
@pytest.fixture
def repository(test_db_file):
    return JsonStoreRepository(test_db_file)

@pytest.fixture
def store_service(repository, logger):
    return StoreService(repository, logger)
```

## Extension Points

### Adding a New Storage Backend

1. Implement the repository protocol:
```python
class PostgresStoreRepository:
    def save_store(self, store: Store) -> None:
        # PostgreSQL implementation
```

2. Update main.py:
```python
repository = PostgresStoreRepository(config.db_url)
```

### Adding a New Field to Store

1. Update domain model:
```python
@dataclass(frozen=True)
class Store:
    name: str
    phone: str
    email: str  # New field
```

2. Add validator:
```python
class EmailValidator:
    def validate(self, email: str) -> str:
        # Validation logic
```

3. Update service:
```python
def create_store(self, name, phone, email):
    validated_email = self.email_validator.validate(email)
    # ...
```

### Adding a New Tool

1. Add implementation to ToolFactory:
```python
def _my_tool_impl(self, input_str: str) -> str:
    # Implementation
```

2. Add to create_tools:
```python
Tool(name="my_tool", func=self._my_tool_impl, description="...")
```

## Best Practices

1. **Keep domain pure**: No framework dependencies in domain layer
2. **Use protocols**: Define interfaces with protocols for flexibility
3. **Immutable entities**: Use frozen dataclasses for domain entities
4. **Dependency injection**: Always inject dependencies
5. **Test isolation**: Use mocks and fixtures for isolated tests
6. **Clear boundaries**: Respect layer boundaries - no skipping layers
7. **Single responsibility**: Each class should have one job
8. **Configuration externalization**: All config in environment variables

## Common Pitfalls to Avoid

1. **Don't let domain depend on infrastructure**
2. **Don't skip layers** (e.g., interface directly accessing repository)
3. **Don't use global variables**
4. **Don't mix business logic with presentation logic**
5. **Don't hard-code dependencies**
6. **Don't create god objects** (objects that do everything)

## Conclusion

This architecture provides:
- **Maintainability**: Clear structure makes code easy to understand
- **Testability**: All components can be tested in isolation
- **Extensibility**: Easy to add new features without breaking existing code
- **Flexibility**: Easy to swap implementations (e.g., storage backends)
- **Scalability**: Well-organized code that can grow with requirements

