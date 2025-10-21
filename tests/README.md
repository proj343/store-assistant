# Test Suite

This directory contains the comprehensive test suite for the Store Assistant application, organized by architectural layer.

## Structure

```
tests/
├── conftest.py                    # Shared fixtures for all tests
├── test_domain/                   # Domain layer tests (14 tests)
│   ├── test_models.py             # Tests for Store, Summary entities
│   └── test_validators.py         # Tests for validation logic
├── test_infrastructure/          # Infrastructure layer tests (16 tests)
│   ├── test_config.py             # Configuration tests
│   ├── test_logging.py            # Logging tests
│   └── test_repositories.py       # Repository tests
├── test_application/             # Application layer tests (17 tests)
│   ├── test_services.py           # Service layer tests
│   └── test_memory.py             # Memory service tests
├── test_interfaces/              # Interface layer tests (33 tests)
│   ├── test_tools.py              # LangChain tools tests
│   └── test_agent.py              # Conversation agent tests
└── test_integration/             # Integration tests (4 tests)
    └── test_end_to_end.py         # End-to-end flow tests
```

## Running Tests

### Run All Tests

```bash
pytest tests/ -v
```

### Run Tests by Layer

**Domain Layer:**
```bash
pytest tests/test_domain/ -v
```

**Infrastructure Layer:**
```bash
pytest tests/test_infrastructure/ -v
```

**Application Layer:**
```bash
pytest tests/test_application/ -v
```

**Interface Layer:**
```bash
pytest tests/test_interfaces/ -v
```

**Integration Tests:**
```bash
pytest tests/test_integration/ -v
```

### Run Specific Test Module

```bash
pytest tests/test_domain/test_models.py -v
pytest tests/test_application/test_services.py -v
```

### Run Specific Test Class

```bash
pytest tests/test_domain/test_models.py::TestStore -v
pytest tests/test_application/test_services.py::TestStoreService -v
```

### Run Specific Test

```bash
pytest tests/test_domain/test_models.py::TestStore::test_create_valid_store -v
```

### Run Tests with Coverage

```bash
pytest tests/ --cov=store_assistant --cov-report=html
```

Open `htmlcov/index.html` to view the coverage report.

### Run Only Integration Tests

```bash
pytest tests/ -v -m integration
```

### Run Tests Excluding Integration

```bash
pytest tests/ -v -m "not integration"
```

## Test Organization

### conftest.py

Contains shared pytest fixtures used across all test modules:
- **File fixtures**: `test_db_file`, `test_trace_file`
- **Config fixtures**: `config`
- **Infrastructure fixtures**: `repository`, `logger`
- **Application fixtures**: `store_service`, `summary_service`, `memory_service`
- **Interface fixtures**: `mock_llm`, `conversation_memory`

### Test Naming Conventions

- Test files: `test_*.py`
- Test classes: `Test*`
- Test methods: `test_*`

### Test Categories

#### Unit Tests (80 tests)
Test individual components in isolation:
- Domain models and validators
- Services with mocked dependencies
- Repositories with temporary files
- Tools with mocked services

#### Integration Tests (4 tests)
Test components working together:
- Complete save and retrieve flows
- Memory persistence across calls
- Error handling scenarios

## Test Fixtures

All fixtures are defined in `conftest.py` and are automatically available to all test modules.

### Example Usage

```python
def test_create_store(store_service):
    """Test creating a store using the store_service fixture."""
    store = store_service.create_store("Test", "(123)456-7890")
    assert store.name == "Test"
```

## Adding New Tests

### 1. Choose the Right Location

- Domain tests → `tests/test_domain/`
- Infrastructure tests → `tests/test_infrastructure/`
- Application tests → `tests/test_application/`
- Interface tests → `tests/test_interfaces/`
- Integration tests → `tests/test_integration/`

### 2. Create Test Class

```python
class TestMyFeature:
    """Tests for my new feature."""
    
    def test_basic_functionality(self, store_service):
        """Test description."""
        # Test implementation
        pass
```

### 3. Use Fixtures

Take advantage of existing fixtures in `conftest.py`:

```python
def test_with_repository(self, repository):
    # Use repository fixture
    pass

def test_with_service(self, store_service):
    # Use store_service fixture
    pass
```

### 4. Add Custom Fixtures

If needed, add new fixtures to `conftest.py`:

```python
@pytest.fixture
def my_custom_fixture():
    """Provide custom test data."""
    return {"key": "value"}
```

## Test Statistics

- **Total Tests**: 84
- **Domain Layer**: 14 tests
- **Infrastructure Layer**: 16 tests
- **Application Layer**: 17 tests
- **Interface Layer**: 33 tests
- **Integration**: 4 tests
- **Coverage**: ~95%

## Best Practices

### 1. Test Independence
Each test should be independent and not rely on other tests.

```python
# Good
def test_create_store(self, repository):
    store = Store(name="Test", phone="(123)456-7890")
    repository.save_store(store)
    # Test completes independently

# Bad - Don't rely on other tests
def test_retrieve_store(self, repository):
    # Assumes store was created in previous test
    store = repository.find_store_by_name("Test")
```

### 2. Use Descriptive Names

```python
# Good
def test_create_store_with_invalid_phone_raises_error(self):
    pass

# Bad
def test_store_1(self):
    pass
```

### 3. One Assertion Per Concept

```python
# Good
def test_store_immutability(self):
    store = Store(name="Test", phone="(123)456-7890")
    with pytest.raises(AttributeError):
        store.name = "New Name"

# Acceptable - related assertions
def test_store_creation(self):
    store = Store(name="Test", phone="(123)456-7890")
    assert store.name == "Test"
    assert store.phone == "(123)456-7890"
```

### 4. Use Fixtures for Setup

```python
# Good - Use fixtures
def test_get_store(self, store_service):
    store_service.create_store("Test", "(123)456-7890")
    retrieved = store_service.get_store("Test")
    assert retrieved is not None

# Bad - Duplicate setup
def test_get_store(self):
    repository = JsonStoreRepository("test.json")
    logger = NullLogger()
    service = StoreService(repository, logger)
    # ...
```

### 5. Clean Up Resources

Fixtures with cleanup:

```python
@pytest.fixture
def temp_file(tmp_path):
    file_path = tmp_path / "test.txt"
    yield str(file_path)
    # Cleanup happens automatically
    if file_path.exists():
        file_path.unlink()
```

## Debugging Tests

### Run with Verbose Output

```bash
pytest tests/ -vv
```

### Show Print Statements

```bash
pytest tests/ -s
```

### Stop on First Failure

```bash
pytest tests/ -x
```

### Run Last Failed Tests

```bash
pytest tests/ --lf
```

### Show Local Variables on Failure

```bash
pytest tests/ -l
```

## Continuous Integration

The test suite is designed to run in CI/CD pipelines:

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests with coverage
pytest tests/ --cov=store_assistant --cov-report=xml --cov-report=term

# Check coverage threshold (example: 90%)
pytest tests/ --cov=store_assistant --cov-fail-under=90
```

## Test Markers

Tests can be marked for selective execution:

```python
@pytest.mark.integration
def test_end_to_end_flow(self):
    """Integration test."""
    pass

@pytest.mark.slow
def test_performance(self):
    """Slow test."""
    pass
```

Run marked tests:

```bash
pytest tests/ -m integration
pytest tests/ -m "not slow"
```

## Troubleshooting

### Import Errors

Ensure you're running tests from the project root:

```bash
cd /path/to/Store_Assistant
pytest tests/
```

### Fixture Not Found

Check that the fixture is defined in `conftest.py` or in the same test file.

### Test Isolation Issues

If tests pass individually but fail when run together, check for:
- Shared state between tests
- Missing fixture cleanup
- File system artifacts

Use `pytest-xdist` for parallel execution to catch isolation issues:

```bash
pip install pytest-xdist
pytest tests/ -n auto
```

## Contributing

When adding new features:

1. Write tests first (TDD approach)
2. Ensure tests pass: `pytest tests/ -v`
3. Check coverage: `pytest tests/ --cov=store_assistant`
4. Update this README if adding new test categories

## Documentation

- [Main README](../README.md) - Application documentation
- [Architecture Guide](../ARCHITECTURE.md) - System design
- [Testing Guide](../README.md#testing) - User testing documentation

