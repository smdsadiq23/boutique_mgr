import frappe

def test_user_boutique_info():
    """Test the get_user_boutique_info methods for different users"""
    
    print("=== Testing Form Behavior for Different Users ===\n")
    
    test_users = [
        ("owner1@test.com", "Boutique Owner 1"),
        ("owner2@test.com", "Boutique Owner 2"), 
        ("mgr03@test.com", "Boutique Manager")
    ]
    
    for user_email, user_desc in test_users:
        print(f"🔍 Testing: {user_desc} ({user_email})")
        
        if not frappe.db.exists("User", {"email": user_email}):
            print(f"  ❌ User not found")
            continue
        
        try:
            # Switch to test user context
            frappe.set_user(user_email)
            
            # Test Customer form method
            from boutique_mgr.boutique_manager.doctype.customer.customer import get_user_boutique_info as customer_info
            customer_result = customer_info()
            print(f"  👥 Customer form info: {customer_result}")
            
            # Test Garment Type form method
            from boutique_mgr.boutique_manager.doctype.garment_type.garment_type import get_user_boutique_info as garment_info
            garment_result = garment_info()
            print(f"  👕 Garment Type form info: {garment_result}")
            
            print()
            
        except Exception as e:
            print(f"  ❌ Error testing user: {str(e)}")
            print()
        finally:
            # Reset to Administrator
            frappe.set_user("Administrator")

def test_sample_data_creation():
    """Test creating sample customer and garment type with proper boutique assignment"""
    
    print("=== Testing Sample Data Creation ===\n")
    
    # Test as Owner 1 (should auto-assign to single boutique or show dropdown)
    frappe.set_user("owner1@test.com")
    owner1_info = frappe.call("boutique_mgr.boutique_manager.doctype.customer.customer.get_user_boutique_info")
    print(f"Owner1 boutique info: {owner1_info}")
    
    # Test as Manager (should auto-assign and hide)
    frappe.set_user("mgr03@test.com")
    manager_info = frappe.call("boutique_mgr.boutique_manager.doctype.customer.customer.get_user_boutique_info")
    print(f"Manager boutique info: {manager_info}")
    
    frappe.set_user("Administrator")

def execute():
    """Main execution function"""
    test_user_boutique_info()
    test_sample_data_creation()