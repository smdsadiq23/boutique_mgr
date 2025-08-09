import frappe
from boutique_mgr.tests.utils.test_helpers import TestHelpers

def debug_auto_assignment():
    """Debug why auto assignment isn't working"""
    
    print("=== Debugging Auto Assignment ===\n")
    
    # Test as manager
    with TestHelpers.switch_user("mgr03@test.com"):
        current_user = frappe.session.user
        user_roles = frappe.get_roles(current_user)
        
        print(f"Current user: {current_user}")
        print(f"User roles: {user_roles}")
        
        # Simulate the auto_assign_boutique logic
        if "Boutique Manager" in user_roles:
            user_doc = frappe.get_doc("User", current_user)
            manager_list = frappe.get_all("Boutique  Manager",
                filters={"email": user_doc.email}, fields=["name"])
            
            print(f"Manager list: {manager_list}")
            
            if manager_list:
                managed_boutiques = frappe.get_all("Boutique Details",
                    filters={"manager": manager_list[0].name}, 
                    fields=["name", "botique_name"])
                
                print(f"Managed boutiques: {managed_boutiques}")
                
                if managed_boutiques:
                    expected_boutique = managed_boutiques[0].name
                    print(f"Should auto-assign to: {expected_boutique}")
                    
                    # Test creating a customer with manual call to auto_assign
                    test_customer = frappe.get_doc({
                        "doctype": "Customer",
                        "customer_name": "Debug Test Customer",
                        "phone_number": "9876543888",
                        "email": "debugtest@test.com"
                    })
                    
                    print(f"Before auto_assign_boutique: boutique = {test_customer.boutique}")
                    
                    # Manually call the method
                    test_customer.auto_assign_boutique()
                    
                    print(f"After auto_assign_boutique: boutique = {test_customer.boutique}")
                    
                    if test_customer.boutique == expected_boutique:
                        print("✅ Auto assignment works correctly when called manually")
                    else:
                        print("❌ Auto assignment failed even when called manually")
                else:
                    print("❌ No managed boutiques found")
            else:
                print("❌ Manager record not found")
        else:
            print("❌ User doesn't have Boutique Manager role")

def test_validation_flow():
    """Test the complete validation flow"""
    
    print("\n=== Testing Complete Validation Flow ===\n")
    
    with TestHelpers.switch_user("mgr03@test.com"):
        try:
            # Create customer and let validation run
            test_customer = frappe.get_doc({
                "doctype": "Customer",
                "customer_name": "Validation Flow Test",
                "phone_number": "9876543777",
                "email": "validationtest@test.com"
            })
            
            print("Before validation:")
            print(f"  Boutique: {test_customer.boutique}")
            
            # Call validate method manually to see what happens
            test_customer.validate()
            
            print("After validation:")
            print(f"  Boutique: {test_customer.boutique}")
            
            # Try to insert
            test_customer.insert(ignore_permissions=True)
            
            print(f"✅ Customer created: {test_customer.name}")
            print(f"  Final boutique: {test_customer.boutique}")
            
        except Exception as e:
            print(f"❌ Error in validation flow: {str(e)}")
            import traceback
            traceback.print_exc()

def execute():
    """Main execution function"""
    debug_auto_assignment()
    test_validation_flow()