# Boutique Manager Tests

This directory contains all test files and utilities for the Boutique Manager application.

## Directory Structure

```
tests/
├── unit/                   # Unit tests for individual components
│   ├── test_permissions.py
│   ├── test_user_roles.py
│   └── test_form_behavior.py
├── integration/            # Integration tests for workflows
│   ├── test_boutique_management.py
│   ├── test_order_creation.py
│   └── test_visibility_restrictions.py
├── fixtures/              # Test data fixtures and samples
│   ├── sample_data.py
│   └── test_users.py
├── data_setup/            # Scripts for setting up test environments
│   ├── install_roles.py
│   ├── setup_email_account.py
│   └── create_sample_data.py
├── debug/                 # Debug and troubleshooting scripts
│   ├── debug_permissions.py
│   ├── debug_manager_assignments.py
│   └── verification_scripts.py
└── utils/                 # Test utilities and helper functions
    ├── test_helpers.py
    ├── data_generators.py
    └── common_assertions.py
```

## Running Tests

### Individual Test Files
```bash
# Run a specific test file
bench execute boutique_mgr.tests.unit.test_permissions.execute

# Run integration tests
bench execute boutique_mgr.tests.integration.test_order_creation.execute
```

### Setup Test Environment
```bash
# Install roles and basic setup
bench execute boutique_mgr.tests.data_setup.install_roles.execute

# Setup email configuration
bench execute boutique_mgr.tests.data_setup.setup_email_account.execute

# Create sample test data
bench execute boutique_mgr.tests.fixtures.sample_data.execute
```

### Debug and Troubleshooting
```bash
# Debug permissions
bench execute boutique_mgr.tests.debug.debug_permissions.execute

# Verify system state
bench execute boutique_mgr.tests.debug.verification_scripts.execute
```

## Test Categories

1. **Unit Tests**: Test individual functions and components in isolation
2. **Integration Tests**: Test complete workflows and user scenarios
3. **Fixtures**: Provide consistent test data for reproducible tests
4. **Data Setup**: Scripts to initialize and configure the test environment
5. **Debug**: Utilities for troubleshooting and system verification
6. **Utils**: Common helper functions and test utilities

## Best Practices

1. **Naming Convention**: Use descriptive names with `test_` prefix
2. **Documentation**: Each test file should have clear docstrings
3. **Isolation**: Tests should not depend on each other
4. **Cleanup**: Tests should clean up after themselves
5. **Assertions**: Use meaningful assertion messages