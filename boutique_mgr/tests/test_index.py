"""
Boutique Manager Test Suite - Index and Quick Access

This file provides easy access to all test modules and categories.
Use this for quick testing during development.
"""

import frappe

def list_all_tests():
    """List all available tests in the system"""
    
    print("📋 BOUTIQUE MANAGER - AVAILABLE TESTS")
    print("=" * 50)
    
    test_categories = {
        "🔧 DATA SETUP": [
            ("install_roles", "Install roles and permissions"),
            ("setup_email_account", "Setup dummy email account"),
            ("sample_data", "Create complete test environment")
        ],
        "🔬 UNIT TESTS": [
            ("test_form_behavior", "Test form behavior for different users"),
            ("test_manager_creation", "Test manager creation workflow")
        ],
        "🔗 INTEGRATION TESTS": [
            ("test_boutique_visibility", "Test boutique visibility restrictions"),
            ("test_boutique_edit", "Test boutique editing permissions"),
            ("test_boutique_order_creation", "Test order creation workflow")
        ],
        "🐛 DEBUG & VERIFICATION": [
            ("debug_permissions", "Debug permission issues"),
            ("debug_manager_visibility", "Debug manager assignment issues"),
            ("final_verification", "Comprehensive system verification")
        ],
        "🎭 FIXTURES": [
            ("demo_manager_creation", "Create demo managers and data")
        ]
    }
    
    for category, tests in test_categories.items():
        print(f"\n{category}:")
        for test_name, description in tests:
            print(f"  • {test_name:<25} - {description}")
    
    print(f"\n📘 USAGE EXAMPLES:")
    print(f"  # Run complete test suite")
    print(f"  bench execute boutique_mgr.tests.run_all_tests.execute")
    print(f"  ")
    print(f"  # Run specific test")
    print(f"  bench execute boutique_mgr.tests.unit.test_form_behavior.execute")
    print(f"  ")
    print(f"  # Setup test environment")
    print(f"  bench execute boutique_mgr.tests.fixtures.sample_data.execute")
    print(f"  ")
    print(f"  # Quick verification")
    print(f"  bench execute boutique_mgr.tests.debug.final_verification.execute")

def quick_setup():
    """Quick setup for development testing"""
    
    print("🚀 QUICK SETUP - Creating minimal test environment")
    print("=" * 50)
    
    try:
        # Basic setup
        from boutique_mgr.tests.data_setup.install_roles import execute as setup_roles
        from boutique_mgr.tests.data_setup.setup_email_account import execute as setup_email
        
        print("\n1. Setting up roles and permissions...")
        setup_roles()
        
        print("\n2. Setting up email account...")
        setup_email()
        
        print("\n✅ Quick setup completed! You can now:")
        print("   • Create boutique owners and managers")
        print("   • Create boutiques and assign managers")
        print("   • Test order creation workflows")
        
    except Exception as e:
        print(f"\n❌ Quick setup failed: {str(e)}")
        return False
    
    return True

def quick_test():
    """Run a quick smoke test of core functionality"""
    
    print("⚡ QUICK TEST - Testing core functionality")
    print("=" * 50)
    
    try:
        # Test form behavior
        from boutique_mgr.tests.unit.test_form_behavior import execute as test_forms
        print("\n1. Testing form behavior...")
        test_forms()
        
        # Test basic visibility
        from boutique_mgr.tests.integration.test_boutique_visibility import execute as test_visibility
        print("\n2. Testing visibility restrictions...")
        test_visibility()
        
        print("\n✅ Quick test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ Quick test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def create_sample_environment():
    """Create a complete sample environment for testing"""
    
    print("🌍 CREATING SAMPLE ENVIRONMENT")
    print("=" * 50)
    
    try:
        from boutique_mgr.tests.fixtures.sample_data import create_complete_test_environment
        result = create_complete_test_environment()
        
        print(f"\n📊 Environment Created:")
        for key, value in result.items():
            print(f"   • {key.replace('_', ' ').title()}: {value}")
        
        return result
        
    except Exception as e:
        print(f"\n❌ Sample environment creation failed: {str(e)}")
        return None

def verify_system():
    """Verify that the system is working correctly"""
    
    print("🔍 SYSTEM VERIFICATION")
    print("=" * 50)
    
    try:
        from boutique_mgr.tests.debug.final_verification import execute as verify
        verify()
        print("\n✅ System verification completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ System verification failed: {str(e)}")
        return False

# Main functions for different use cases
def execute():
    """Default execution - list all available tests"""
    list_all_tests()

def execute_quick_setup():
    """Execute quick setup"""
    return quick_setup()

def execute_quick_test():
    """Execute quick test"""
    return quick_test()

def execute_sample_env():
    """Execute sample environment creation"""
    return create_sample_environment()

def execute_verify():
    """Execute system verification"""
    return verify_system()

# Convenience shortcuts
def help():
    """Show help information"""
    list_all_tests()