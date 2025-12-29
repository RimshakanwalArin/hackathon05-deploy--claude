# Event-Driven Architecture Tests [T019]

Comprehensive test suite for Phase V event-driven architecture, covering event serialization, caching, state management, and recovery strategies.

## Test Structure

### Test Files

| File | Focus | Tests |
|------|-------|-------|
| `test_events.py` | Event serialization and schema validation | 17 tests |
| `test_cache.py` | TaskCacheRepository caching operations | 18 tests |
| `test_recovery.py` | StateRecoveryManager resilience patterns | 15 tests |
| `test_invalidation.py` | Cache invalidation and refresh strategies | 14 tests |
| `test_e2e.py` | End-to-end event-driven workflows | 13 tests |
| **Total** | | **77 tests** |

### Test Categories

#### Unit Tests (Fast, Isolated)
- Event serialization/deserialization
- Cache operations (single/bulk)
- Recovery strategy logic
- Invalidation routing
- Schema validation

Run: `pytest -m unit`

#### Integration Tests (Moderate Speed)
- Round-trip serialization
- Cache-recovery coordination
- Event batch processing
- Multi-component interactions

Run: `pytest -m integration`

#### End-to-End Tests (Complete Workflows)
- Task creation to cache flow
- Update with invalidation and recovery
- Batch event processing
- Error recovery scenarios
- Multi-event interactions

Run: `pytest tests/test_e2e.py`

## Fixtures

### Core Fixtures (conftest.py)

| Fixture | Type | Purpose |
|---------|------|---------|
| `settings` | Settings | Test configuration |
| `sample_task_data` | Dict | Task data for tests |
| `sample_event` | Event | Event object |
| `sample_event_dict` | Dict | Event dictionary |
| `mock_state_client` | AsyncMock | Mock DaprStateStoreClient |
| `cache_repository` | TaskCacheRepository | Cache instance |
| `invalidation_strategy` | CacheInvalidationStrategy | Invalidation handler |
| `refresh_strategy` | CacheRefreshStrategy | Refresh handler |
| `recovery_manager` | StateRecoveryManager | Recovery instance |
| `sample_cached_item` | CachedItem | Cached item example |
| `sample_tasks` | List | Multiple tasks |
| `sample_events` | List | Multiple events |

## Running Tests

### All Tests
```bash
pytest tests/
```

### Specific Test Category
```bash
# Unit tests only (fast)
pytest -m unit

# Integration tests
pytest -m integration

# End-to-end tests
pytest tests/test_e2e.py
```

### Specific Test File
```bash
pytest tests/test_cache.py
```

### Specific Test Class
```bash
pytest tests/test_events.py::TestEventSerializer
```

### Specific Test
```bash
pytest tests/test_cache.py::TestTaskCacheRepository::test_cache_task_success
```

### With Coverage
```bash
pytest --cov=src --cov-report=term-missing
```

### With Verbose Output
```bash
pytest -v tests/
```

### Run Tests Matching Pattern
```bash
pytest -k "cache" -v
```

### Fail on First Error
```bash
pytest -x tests/
```

## Test Coverage

### Event Serialization (test_events.py)
- ✅ Serialize valid events
- ✅ Deserialize valid events
- ✅ Validate against schemas
- ✅ Handle invalid JSON
- ✅ Batch JSONL processing
- ✅ Round-trip serialization
- ✅ Multiple event types
- ✅ Schema versioning
- ✅ All 13 event types defined

### Cache Repository (test_cache.py)
- ✅ Single task caching
- ✅ Custom TTL settings
- ✅ Cache hits and misses
- ✅ Cache expiration
- ✅ Bulk operations
- ✅ User task lists
- ✅ Cache invalidation
- ✅ Metrics collection
- ✅ Error handling

### Recovery Strategies (test_recovery.py)
- ✅ CACHE_FIRST strategy
- ✅ DB_FIRST strategy
- ✅ DUAL_CHECK strategy
- ✅ BYPASS_CACHE strategy
- ✅ Cache-DB sync
- ✅ Bulk recovery
- ✅ Consistency checking
- ✅ Recovery statistics
- ✅ Fallback mechanisms

### Invalidation Strategy (test_invalidation.py)
- ✅ Immediate invalidation
- ✅ Write-through caching
- ✅ Batch event handling
- ✅ Error handling
- ✅ Strategy routing
- ✅ Refresh intervals
- ✅ On-demand refresh
- ✅ Stale cache detection

### End-to-End Flows (test_e2e.py)
- ✅ Task creation workflow
- ✅ Task update with invalidation
- ✅ Cache recovery
- ✅ Consistency checks
- ✅ Rapid updates
- ✅ Concurrent reads
- ✅ Cache miss fallback
- ✅ Partial failures
- ✅ Error recovery

## Key Test Scenarios

### 1. Happy Path: Create Task
```python
# Event created → Serialized → Deserialized → Cache updated
```

### 2. Update with Invalidation
```python
# Task updated → Event published → Cache invalidated → User retrieves fresh data
```

### 3. Cache Miss Recovery
```python
# Cache miss → Fallback to DB → Cache updated → Future hit
```

### 4. Consistency Recovery
```python
# Cache diverges from DB → DUAL_CHECK detects → Cache synced
```

### 5. Error Recovery
```python
# DB unavailable → Fall back to cache → Record recovery attempt
```

## Assertions

All tests use standard pytest assertions:

```python
assert result is True
assert cache.cache_hits == 1
assert result.success is True
assert result.source == "database"
assert len(results) == 3
```

## Mocking Strategy

- `mock_state_client`: AsyncMock for DaprStateStoreClient HTTP calls
- `cache_repository`: Real TaskCacheRepository with mocked state client
- `invalidation_strategy`: Real strategy with mocked cache
- `recovery_manager`: Real manager with mocked dependencies

## Performance Notes

- Unit tests: < 100ms each
- Integration tests: < 500ms each
- E2E tests: < 1s each
- Total suite: ~5-10 seconds

## Dependencies

```
pytest>=7.0
pytest-asyncio
pytest-mock
pytest-cov (optional)
pytest-timeout (optional)
```

## CI/CD Integration

Example GitHub Actions workflow:

```yaml
- name: Run tests
  run: |
    pytest --cov=src --cov-report=xml
    pytest -m unit  # Fast tests
    pytest tests/test_e2e.py  # E2E tests
```

## Debugging Tests

### Enable Debug Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Print Statements
```python
def test_something():
    print("\n Debug: variable value =", variable)
    pytest.set_trace()  # Breakpoint
```

### Run Single Test with Output
```bash
pytest -s tests/test_cache.py::TestTaskCacheRepository::test_cache_task_success
```

## Common Issues

### AsyncMock Not Working
```python
# Ensure fixture is async
@pytest.fixture
async def mock_state_client():
    client = AsyncMock(...)
    return client
```

### Test Timeout
Increase in `pytest.ini`:
```ini
timeout = 60
```

### Import Errors
Ensure `sys.path` is set in conftest.py:
```python
sys.path.insert(0, str(Path(__file__).parent.parent))
```

## Test Maintenance

### When Adding New Features
1. Add unit tests for new logic
2. Add integration tests for component interaction
3. Update E2E tests for new workflows
4. Update this README

### When Fixing Bugs
1. Create failing test that reproduces bug
2. Fix implementation
3. Verify test passes
4. Add to regression test suite

## References

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest-asyncio](https://pytest-asyncio.readthedocs.io/)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [FastAPI Testing](https://fastapi.tiangolo.com/advanced/testing-events/)
