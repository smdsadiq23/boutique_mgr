# Boutique Manager - Testing Guide

## 🎯 Quick Start

### Run All Tests
```bash
# Complete test suite with setup and verification
bench execute boutique_mgr.tests.run_all_tests.execute

# Quick setup for development
bench execute boutique_mgr.tests.test_index.execute_quick_setup

# Quick smoke test
bench execute boutique_mgr.tests.test_index.execute_quick_test
```

### View Available Tests
```bash
# See all available tests and usage examples
bench execute boutique_mgr.tests.test_index.execute
```

## 📁 Test Structure

```
boutique_mgr/tests/
├── 🔧 data_setup/          # Environment setup scripts
│   ├── install_roles.py
│   └── setup_email_account.py
├── 🔬 unit/                # Unit tests for components
│   ├── test_form_behavior.py
│   └── test_manager_creation.py
├── 🔗 integration/         # End-to-end workflow tests
│   ├── test_boutique_visibility.py
│   ├── test_boutique_edit.py
│   └── test_boutique_order_creation.py
├── 🎭 fixtures/            # Test data and samples
│   ├── sample_data.py
│   └── demo_manager_creation.py
├── 🐛 debug/               # Debug and troubleshooting
│   ├── debug_permissions.py
│   ├── debug_manager_visibility.py
│   └── final_verification.py
├── 🛠️ utils/               # Helper functions
│   └── test_helpers.py
├── run_all_tests.py        # Complete test suite runner
└── test_index.py           # Test index and quick access
```

## 🚀 Common Usage Patterns

### 1. Setting Up Development Environment
```bash
# Install roles and permissions
bench execute boutique_mgr.tests.data_setup.install_roles.execute

# Setup email account (prevents email errors)
bench execute boutique_mgr.tests.data_setup.setup_email_account.execute

# Create complete test environment with sample data
bench execute boutique_mgr.tests.fixtures.sample_data.execute
```

### 2. Running Specific Test Categories
```bash
# Unit tests only
bench execute boutique_mgr.tests.run_all_tests.execute_unit

# Integration tests only  
bench execute boutique_mgr.tests.run_all_tests.execute_integration

# Debug scripts only
bench execute boutique_mgr.tests.run_all_tests.execute_debug
```

### 3. Individual Test Files
```bash
# Test form behavior for different user roles
bench execute boutique_mgr.tests.unit.test_form_behavior.execute

# Test boutique visibility restrictions
bench execute boutique_mgr.tests.integration.test_boutique_visibility.execute

# Debug permission issues
bench execute boutique_mgr.tests.debug.debug_permissions.execute

# Verify complete system state
bench execute boutique_mgr.tests.debug.final_verification.execute
```

### 4. Troubleshooting
```bash
# Debug manager assignment issues
bench execute boutique_mgr.tests.debug.debug_manager_visibility.execute

# Fix common issues
bench execute boutique_mgr.tests.debug.fix_user_roles.execute
bench execute boutique_mgr.tests.debug.fix_role_profile.execute

# Comprehensive system verification
bench execute boutique_mgr.tests.debug.final_verification.execute
```

## 🧪 Test Categories Explained

### Data Setup Scripts
- **Purpose**: Initialize the system for testing
- **When to use**: Before running other tests or setting up new environments
- **Key files**: `install_roles.py`, `setup_email_account.py`

### Unit Tests  
- **Purpose**: Test individual components in isolation
- **When to use**: During development to verify specific functionality
- **Key files**: `test_form_behavior.py`, `test_manager_creation.py`

### Integration Tests
- **Purpose**: Test complete user workflows and system integration
- **When to use**: After changes to verify end-to-end functionality
- **Key files**: `test_boutique_visibility.py`, `test_boutique_order_creation.py`

### Fixtures
- **Purpose**: Create consistent test data and sample environments
- **When to use**: When you need reproducible test scenarios
- **Key files**: `sample_data.py`, `demo_manager_creation.py`

### Debug Scripts
- **Purpose**: Troubleshoot issues and verify system state
- **When to use**: When investigating problems or verifying fixes
- **Key files**: `debug_permissions.py`, `final_verification.py`

## 📊 Test Results Interpretation

### ✅ Success Indicators
- All setup scripts complete without errors
- Form behavior tests show correct role-based functionality
- Visibility tests confirm data isolation
- Order creation works without email errors

### ❌ Common Issues and Solutions

**Email Account Errors**
```bash
# Solution: Setup email account
bench execute boutique_mgr.tests.data_setup.setup_email_account.execute
```

**Permission Errors**
```bash
# Solution: Debug and fix permissions
bench execute boutique_mgr.tests.debug.debug_permissions.execute
bench execute boutique_mgr.tests.debug.fix_user_roles.execute
```

**Manager Assignment Issues**
```bash
# Solution: Debug manager assignments
bench execute boutique_mgr.tests.debug.debug_manager_visibility.execute
bench execute boutique_mgr.tests.debug.fix_manager_assignments.execute
```

**Role Profile Issues**
```bash
# Solution: Fix role profiles
bench execute boutique_mgr.tests.debug.fix_role_profile.execute
```

## 🔄 Development Workflow

### 1. Initial Setup
```bash
bench execute boutique_mgr.tests.test_index.execute_quick_setup
```

### 2. Make Changes
- Modify your code
- Add new features

### 3. Test Changes
```bash
# Quick test
bench execute boutique_mgr.tests.test_index.execute_quick_test

# Or full suite
bench execute boutique_mgr.tests.run_all_tests.execute
```

### 4. Debug Issues
```bash
# If tests fail, run debug scripts
bench execute boutique_mgr.tests.debug.final_verification.execute
```

### 5. Clean Environment (Optional)
```bash
# Clean up test data if needed
bench execute boutique_mgr.tests.fixtures.sample_data.cleanup_test_environment
```

## 🛠️ Creating New Tests

### Using Test Helpers
```python
from boutique_mgr.tests.utils.test_helpers import TestHelpers

# Create test data
user = TestHelpers.create_test_user("test@example.com", ["Boutique Owner"])
boutique = TestHelpers.create_test_boutique("Test Boutique", "Owner 1")

# Use context manager for user switching
with TestHelpers.switch_user("test@example.com"):
    # Test code here
    pass

# Verify results
results = TestHelpers.verify_user_roles("test@example.com", ["Boutique Owner"])
TestHelpers.print_test_results("User Role Test", results)
```

## 📈 Performance Tips

1. **Run specific categories** instead of full suite during development
2. **Use quick_setup** for faster environment initialization  
3. **Clean up test data** periodically to avoid database bloat
4. **Run debug scripts** first to identify issues quickly

## 🆘 Getting Help

1. **View all tests**: `bench execute boutique_mgr.tests.test_index.execute`
2. **Quick setup**: `bench execute boutique_mgr.tests.test_index.execute_quick_setup`
3. **System verification**: `bench execute boutique_mgr.tests.debug.final_verification.execute`
4. **Check test structure**: Review `/boutique_mgr/tests/README.md`