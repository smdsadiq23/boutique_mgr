# Cleanup Recommendation

## 📁 Old Setup Directory

The files in `/boutique_mgr/setup/` have been moved to the new organized test structure under `/boutique_mgr/tests/`.

### Files Moved:

**Data Setup** → `tests/data_setup/`
- `install_roles.py` 
- `setup_email_account.py`

**Unit Tests** → `tests/unit/`
- `test_form_behavior.py`
- `test_manager_creation.py`

**Integration Tests** → `tests/integration/`
- `test_boutique_visibility.py`
- `test_boutique_order_creation.py`
- `test_boutique_edit.py`

**Debug Scripts** → `tests/debug/`
- `debug_permissions.py`
- `debug_manager_visibility.py`
- `final_verification.py`
- `fix_*.py` (all fix scripts)
- `update_existing_managers.py`

**Fixtures** → `tests/fixtures/`
- `demo_manager_creation.py`

## 🗑️ Safe to Remove

Once you verify that the new test structure works correctly, you can safely remove the old setup directory:

```bash
# CAUTION: Only run this after verifying the new structure works
rm -rf /Users/test/Documents/Frappe-WS/frappe-bench/apps/boutique_mgr/boutique_mgr/setup/
```

## ✅ Verification Steps

Before removing the old directory, verify the new structure works:

1. **Test the new structure:**
   ```bash
   bench execute boutique_mgr.tests.test_index.execute
   ```

2. **Run a quick test:**
   ```bash
   bench execute boutique_mgr.tests.test_index.execute_quick_test
   ```

3. **Verify a specific moved file:**
   ```bash
   bench execute boutique_mgr.tests.data_setup.setup_email_account.check_email_settings
   ```

4. **Run system verification:**
   ```bash
   bench execute boutique_mgr.tests.debug.final_verification.execute
   ```

## 📋 Benefits of New Structure

✅ **Organized by purpose** (unit, integration, debug, fixtures)  
✅ **Common utilities** shared across all tests  
✅ **Easy navigation** with clear directory structure  
✅ **Comprehensive documentation** with usage examples  
✅ **Test runners** for different scenarios  
✅ **Helper functions** for creating test data  
✅ **Consistent naming** and imports

## 🚀 Next Steps

1. Update any documentation or scripts that reference the old `/setup/` paths
2. Train team members on the new test structure  
3. Use the new testing guide for development workflows
4. Consider adding the new structure to your development documentation