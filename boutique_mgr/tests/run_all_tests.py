import frappe
import time

def run_all_tests():
    """Run all tests in sequence with proper setup and teardown"""
    
    print("🧪 BOUTIQUE MANAGER - COMPLETE TEST SUITE")
    print("=" * 60)
    
    start_time = time.time()
    test_results = {}
    
    try:
        # Step 1: Setup test environment
        print("\n🔧 STEP 1: Setting up test environment...")
        from boutique_mgr.tests.data_setup.install_roles import execute as setup_roles
        from boutique_mgr.tests.data_setup.setup_email_account import execute as setup_email
        from boutique_mgr.tests.fixtures.sample_data import create_complete_test_environment
        
        setup_roles()
        setup_email()
        env_stats = create_complete_test_environment()
        test_results["environment_setup"] = "✅ PASSED"
        
        # Step 2: Run unit tests
        print(f"\n🔬 STEP 2: Running unit tests...")
        from boutique_mgr.tests.unit.test_form_behavior import execute as test_forms
        from boutique_mgr.tests.unit.test_manager_creation import execute as test_managers
        
        test_forms()
        test_managers()
        test_results["unit_tests"] = "✅ PASSED"
        
        # Step 3: Run integration tests  
        print(f"\n🔗 STEP 3: Running integration tests...")
        from boutique_mgr.tests.integration.test_boutique_visibility import execute as test_visibility
        from boutique_mgr.tests.integration.test_boutique_edit import execute as test_edit
        from boutique_mgr.tests.integration.test_boutique_order_creation import execute as test_orders
        
        test_visibility()
        test_edit()
        test_orders()
        test_results["integration_tests"] = "✅ PASSED"
        
        # Step 4: Run verification tests
        print(f"\n✅ STEP 4: Running verification tests...")
        from boutique_mgr.tests.debug.final_verification import execute as verify_system
        
        verify_system()
        test_results["verification_tests"] = "✅ PASSED"
        
        # Step 5: Cleanup (optional)
        # print(f"\\n🧹 STEP 5: Cleaning up test data...")
        # from boutique_mgr.tests.fixtures.sample_data import cleanup_test_environment
        # cleanup_test_environment()
        
    except Exception as e:
        print(f"\n❌ TEST SUITE FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        test_results["error"] = str(e)
    
    # Final results
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n" + "=" * 60)
    print(f"📊 TEST RESULTS SUMMARY")
    print(f"=" * 60)
    
    for test_name, result in test_results.items():
        print(f"{result} {test_name.replace('_', ' ').title()}")
    
    print(f"\n⏱️  Total execution time: {duration:.2f} seconds")
    
    if all("✅" in result for result in test_results.values()):
        print(f"🎉 ALL TESTS PASSED! System is ready for use.")
    else:
        print(f"❌ Some tests failed. Check logs above for details.")
    
    return test_results

def run_specific_test_category(category):
    """Run tests for a specific category"""
    
    print(f"🧪 Running {category.upper()} tests...")
    print("=" * 40)
    
    try:
        if category == "unit":
            from boutique_mgr.tests.unit.test_form_behavior import execute as test_forms
            from boutique_mgr.tests.unit.test_manager_creation import execute as test_managers
            test_forms()
            test_managers()
            
        elif category == "integration":
            from boutique_mgr.tests.integration.test_boutique_visibility import execute as test_visibility
            from boutique_mgr.tests.integration.test_boutique_edit import execute as test_edit
            from boutique_mgr.tests.integration.test_boutique_order_creation import execute as test_orders
            test_visibility()
            test_edit() 
            test_orders()
            
        elif category == "debug":
            from boutique_mgr.tests.debug.debug_permissions import execute as debug_perms
            from boutique_mgr.tests.debug.debug_manager_visibility import execute as debug_mgrs
            debug_perms()
            debug_mgrs()
            
        elif category == "setup":
            from boutique_mgr.tests.data_setup.install_roles import execute as setup_roles
            from boutique_mgr.tests.data_setup.setup_email_account import execute as setup_email
            setup_roles()
            setup_email()
            
        else:
            print(f"❌ Unknown test category: {category}")
            print("Available categories: unit, integration, debug, setup")
            return False
            
        print(f"✅ {category.upper()} tests completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ {category.upper()} tests failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def execute():
    """Main execution function - runs all tests"""
    return run_all_tests()

# Additional convenience functions that can be called directly
def execute_unit():
    """Run only unit tests"""
    return run_specific_test_category("unit")

def execute_integration():
    """Run only integration tests"""
    return run_specific_test_category("integration")

def execute_setup():
    """Run only setup scripts"""
    return run_specific_test_category("setup")

def execute_debug():
    """Run only debug scripts"""
    return run_specific_test_category("debug")