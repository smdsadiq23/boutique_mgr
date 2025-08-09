import frappe
from boutique_mgr.tests.utils.test_helpers import TestHelpers

def test_customer_quick_entry():
    """Test customer creation through quick entry for different user roles"""
    
    print("=== Testing Customer Quick Entry ===\n")
    
    test_users = [
        ("mgr03@test.com", "Boutique Manager"),
        ("owner1@test.com", "Boutique Owner (multiple boutiques)"),
        ("owner3@test.com", "Boutique Owner (single boutique)")
    ]
    
    for user_email, user_desc in test_users:
        print(f"🔍 Testing: {user_desc} ({user_email})")
        
        if not frappe.db.exists("User", {"email": user_email}):
            print(f"  ❌ User not found")
            continue
        
        try:
            with TestHelpers.switch_user(user_email):
                # Test auto-assignment logic by creating a customer
                test_customer_name = f"Quick Entry Test Customer"
                unique_phone = f"9876500{hash(user_email) % 1000:03d}"
                
                # Create customer without specifying boutique (should auto-assign)
                customer = frappe.get_doc({
                    "doctype": "Customer",
                    "customer_name": test_customer_name,
                    "phone_number": unique_phone,
                    "email": f"quicktest{hash(user_email) % 1000}@test.com",
                    "address": "Test Address"
                    # Note: boutique field is intentionally left empty to test auto-assignment
                })
                
                # This should trigger the validation and auto-assign boutique
                customer.insert()
                
                if customer.boutique:
                    boutique_name = frappe.get_value("Boutique Details", customer.boutique, "botique_name")
                    print(f"  ✅ Customer created successfully")
                    print(f"    Customer: {customer.name}")
                    print(f"    Auto-assigned boutique: {boutique_name}")
                else:
                    print(f"  ❌ Customer created but boutique not assigned")
                
        except Exception as e:
            if "Please select which boutique" in str(e):
                print(f"  ✅ Correctly blocked creation (multiple boutiques - selection required)")
            elif "No boutique access" in str(e):
                print(f"  ❌ No boutique access: {str(e)}")
            else:
                print(f"  ❌ Unexpected error: {str(e)}")
                import traceback
                traceback.print_exc()
        
        print()

def test_garment_type_quick_entry():
    """Test garment type creation through quick entry for different user roles"""
    
    print("=== Testing Garment Type Quick Entry ===\n")
    
    test_users = [
        ("mgr03@test.com", "Boutique Manager"),
        ("owner3@test.com", "Boutique Owner (single boutique)")
    ]
    
    for user_email, user_desc in test_users:
        print(f"🔍 Testing: {user_desc} ({user_email})")
        
        if not frappe.db.exists("User", {"email": user_email}):
            print(f"  ❌ User not found")
            continue
        
        try:
            with TestHelpers.switch_user(user_email):
                # Test auto-assignment logic by creating a garment type
                test_garment_name = f"Quick Entry Test Garment {hash(user_email) % 1000}"
                
                # Create garment type without specifying boutique (should auto-assign)
                garment = frappe.get_doc({
                    "doctype": "Garment Type",
                    "garment_type_name": test_garment_name
                    # Note: boutique field is intentionally left empty to test auto-assignment
                })
                
                # This should trigger the validation and auto-assign boutique
                garment.insert()
                
                if garment.boutique:
                    boutique_name = frappe.get_value("Boutique Details", garment.boutique, "botique_name")
                    print(f"  ✅ Garment type created successfully")
                    print(f"    Garment: {garment.name}")
                    print(f"    Auto-assigned boutique: {boutique_name}")
                else:
                    print(f"  ❌ Garment type created but boutique not assigned")
                
        except Exception as e:
            if "Please select which boutique" in str(e):
                print(f"  ✅ Correctly blocked creation (multiple boutiques - selection required)")
            elif "No boutique access" in str(e):
                print(f"  ❌ No boutique access: {str(e)}")
            else:
                print(f"  ❌ Unexpected error: {str(e)}")
        
        print()

def test_server_side_validation():
    """Test server-side validation for boutique auto-assignment"""
    
    print("=== Testing Server-Side Validation ===\n")
    
    # Test as manager
    with TestHelpers.switch_user("mgr03@test.com"):
        # Get manager's boutique info first
        from boutique_mgr.boutique_manager.doctype.customer.customer import get_user_boutique_info
        user_info = get_user_boutique_info()
        
        if user_info and user_info.get("role") == "manager":
            expected_boutique = user_info.get("boutique")
            print(f"Manager should auto-assign to: {expected_boutique}")
            
            # Test Customer auto-assignment
            test_customer = frappe.get_doc({
                "doctype": "Customer",
                "customer_name": "Server Validation Test",
                "phone_number": "9876543999",
                "email": "servertest@test.com"
            })
            
            # Call validate directly (simulating what happens during save)
            test_customer.auto_assign_boutique()
            
            if test_customer.boutique == expected_boutique:
                print(f"  ✅ Customer server-side validation works correctly")
            else:
                print(f"  ❌ Customer server-side validation failed")
            
            # Test Garment Type auto-assignment  
            test_garment = frappe.get_doc({
                "doctype": "Garment Type",
                "garment_type_name": "Server Validation Test Garment"
            })
            
            # Call validate directly (simulating what happens during save)
            test_garment.auto_assign_boutique()
            
            if test_garment.boutique == expected_boutique:
                print(f"  ✅ Garment Type server-side validation works correctly")
            else:
                print(f"  ❌ Garment Type server-side validation failed")
        else:
            print(f"  ⚠️  Manager user info not found or invalid")

def cleanup_test_data():
    """Clean up test data created during quick entry tests"""
    
    print("=== Cleaning Up Quick Entry Test Data ===\n")
    
    try:
        # Clean up test customers
        test_customers = frappe.get_all("Customer", 
            filters={
                "customer_name": ["like", "%Quick Entry Test%"]
            })
        
        for customer in test_customers:
            frappe.delete_doc("Customer", customer.name, ignore_permissions=True, force=True)
        
        print(f"  ✅ Cleaned up {len(test_customers)} test customers")
        
        # Clean up test garment types
        test_garments = frappe.get_all("Garment Type",
            filters={
                "garment_type_name": ["like", "%Quick Entry Test%"]
            })
        
        for garment in test_garments:
            frappe.delete_doc("Garment Type", garment.name, ignore_permissions=True, force=True)
        
        print(f"  ✅ Cleaned up {len(test_garments)} test garment types")
        
        frappe.db.commit()
        print(f"  ✅ Cleanup completed successfully")
        
    except Exception as e:
        print(f"  ⚠️  Cleanup error: {str(e)}")

def execute():
    """Main execution function"""
    try:
        test_server_side_validation()
        test_customer_quick_entry()
        test_garment_type_quick_entry()
        print("\n" + "="*50)
        print("🎉 Quick Entry Tests Completed!")
        print("✅ Managers should now be able to use quick entry without boutique selection")
        print("✅ Owners with single boutiques should auto-assign")
        print("✅ Owners with multiple boutiques will be prompted to select")
    finally:
        # Optional cleanup
        # cleanup_test_data()
        pass