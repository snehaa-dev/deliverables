# Integration Testing Guide

## Overview
This document provides comprehensive instructions for running integration tests for the Social Media Manager CLI AI project.

## Test Structure

### Test Files
- `tests/test_auth_integration.py` - Authentication endpoint tests
- `tests/test_ai_integration.py` - AI functionality tests  
- `tests/test_posts_integration.py` - Post creation tests
- `tests/test_edge_cases.py` - Error handling and edge cases
- `tests/test_main_integration.py` - Main application tests
- `tests/conftest.py` - Test configuration and fixtures

### Test Categories
- **Authentication Tests**: Token save/retrieve/delete operations
- **AI Tests**: Content generation, image analysis, hashtag generation
- **Posts Tests**: Social media post creation with various scenarios
- **Edge Cases**: Error handling, malformed data, network issues
- **Main App Tests**: Root endpoints, health checks, CORS

## Prerequisites

### 1. Install Test Dependencies
```bash
cd backend
source ../venv/bin/activate
pip install -r test_requirements.txt
```

### 2. Database Setup
Tests use a separate test database (`test_socialcli`) that is automatically created and cleaned up.

### 3. Environment Variables
Tests automatically set:
- `TESTING=true`
- `DB_NAME=test_socialcli`
- `API_BASE_URL=http://testserver`

## Running Tests

### Quick Start
```bash
cd backend
./run_tests.sh
```

### Manual Test Execution

#### Run All Tests
```bash
pytest tests/ -v
```

#### Run Specific Test Categories
```bash
# Authentication tests only
pytest tests/test_auth_integration.py -v

# AI functionality tests only
pytest tests/test_ai_integration.py -v

# Post creation tests only
pytest tests/test_posts_integration.py -v

# Edge cases only
pytest tests/test_edge_cases.py -v
```

#### Run Tests by Markers
```bash
# Run only integration tests
pytest -m integration -v

# Run only auth-related tests
pytest -m auth -v

# Run only AI-related tests
pytest -m ai -v

# Run only post-related tests
pytest -m posts -v
```

#### Run Specific Test Functions
```bash
# Run a specific test
pytest tests/test_auth_integration.py::TestAuthIntegration::test_save_twitter_token_success -v

# Run tests matching a pattern
pytest -k "twitter_token" -v
```

## Coverage Testing

### Generate Coverage Report
```bash
pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
```

### Coverage Commands
```bash
# Basic coverage
pytest --cov=app tests/

# HTML coverage report
pytest --cov=app --cov-report=html tests/
# View: open htmlcov/index.html

# Terminal coverage with missing lines
pytest --cov=app --cov-report=term-missing tests/

# XML coverage (for CI/CD)
pytest --cov=app --cov-report=xml tests/

# Fail if coverage below 80%
pytest --cov=app --cov-fail-under=80 tests/
```

### Coverage Targets
- **Target**: 80% minimum coverage
- **Current modules covered**:
  - `app/routes/` - API endpoints
  - `app/models.py` - Database models
  - `app/services/` - Business logic
  - `app/main.py` - Application setup

## Test Configuration

### pytest.ini Settings
```ini
[tool:pytest]
testpaths = tests
addopts = -v --tb=short --cov=app --cov-report=term-missing --cov-fail-under=80
asyncio_mode = auto
markers =
    integration: integration tests
    auth: authentication tests
    ai: AI functionality tests
    posts: post creation tests
```

### Fixtures Available
- `client` - FastAPI test client
- `async_client` - Async test client
- `mock_twitter_api` - Mocked Twitter API
- `mock_ollama` - Mocked Ollama LLM service
- `sample_twitter_token` - Sample token data
- `sample_image` - Test image file
- `test_db` - Test database setup/teardown
- `clean_database` - Database cleanup between tests

## Test Scenarios Covered

### Happy Path Tests
- ✅ Save/retrieve/delete Twitter tokens
- ✅ Generate AI content for different platforms
- ✅ Create posts with text and images
- ✅ Improve content with different tones
- ✅ Generate hashtags
- ✅ Analyze images with AI

### Error Scenarios
- ✅ Missing required fields
- ✅ Invalid JSON payloads
- ✅ Database connection failures
- ✅ Twitter API errors
- ✅ Ollama service unavailable
- ✅ Invalid file uploads
- ✅ Rate limiting simulation

### Edge Cases
- ✅ Unicode characters and emojis
- ✅ Very long messages
- ✅ Special characters in user IDs
- ✅ SQL injection attempts
- ✅ Concurrent operations
- ✅ Network timeouts
- ✅ Large file uploads

## Troubleshooting

### Common Issues

#### Database Connection Error
```bash
# Ensure PostgreSQL is running
sudo systemctl start postgresql

# Check database credentials in .env
DB_HOST=localhost
DB_USER=postgres
DB_PASSWORD=postgres123
DB_PORT=5432
```

#### Test Dependencies Missing
```bash
pip install -r test_requirements.txt
```

#### Permission Denied on run_tests.sh
```bash
chmod +x run_tests.sh
```

#### Coverage Below 80%
If coverage is below 80%, add tests for:
1. Uncovered code paths
2. Error handling branches
3. Edge cases in business logic
4. Integration between modules

### Debugging Tests
```bash
# Run with detailed output
pytest tests/ -v -s

# Run single test with debugging
pytest tests/test_auth_integration.py::test_name -v -s --pdb

# Show local variables on failure
pytest tests/ --tb=long -v
```

## Continuous Integration

### GitHub Actions Example
```yaml
name: Integration Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:13
        env:
          POSTGRES_PASSWORD: postgres123
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.12
      - name: Install dependencies
        run: |
          pip install -r backend/requirements.txt
          pip install -r backend/test_requirements.txt
      - name: Run tests
        run: |
          cd backend
          pytest tests/ --cov=app --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v1
```

## Performance Testing

### Load Testing Example
```bash
# Install locust for load testing
pip install locust

# Create locustfile.py for API load testing
# Run load tests
locust -f locustfile.py --host=http://localhost:8000
```

## Best Practices

1. **Test Isolation**: Each test is independent and cleans up after itself
2. **Mocking**: External services (Twitter, Ollama) are mocked for reliability
3. **Data Fixtures**: Reusable test data through pytest fixtures
4. **Error Testing**: Every error path is tested
5. **Integration Focus**: Tests validate end-to-end workflows
6. **Coverage Goals**: Maintain >80% code coverage
7. **Fast Execution**: Tests run quickly for developer productivity

## Contributing

When adding new features:
1. Write integration tests first (TDD approach)
2. Ensure tests cover happy path and error scenarios
3. Add appropriate markers (`@pytest.mark.integration`, etc.)
4. Update this documentation if needed
5. Verify coverage remains above 80%
