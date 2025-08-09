import frappe

def test_boutique_edit_access():
    """Test that users can edit existing boutiques without errors"""
    
    print("=== Testing Boutique Details Edit Access ===\n")
    
    # Test users
    test_users = [
        ("owner1@test.com", "Boutique Owner 1"),
        ("mgr03@test.com", "Boutique Manager")
    ]
    
    for user_email, user_desc in test_users:
        print(f"🔍 Testing edit access: {user_desc} ({user_email})")
        
        if not frappe.db.exists("User", {"email": user_email}):
            print(f"  ❌ User not found")
            continue
        
        try:
            # Switch to test user context
            frappe.set_user(user_email)
            
            # Get boutiques this user should have access to
            from boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details import get_permission_query_conditions
            query_condition = get_permission_query_conditions(user_email)
            
            if query_condition and query_condition != "1 = 0":
                # Execute query to get accessible boutiques
                accessible_boutiques = frappe.db.sql(f"""
                    SELECT name, botique_name, owner_name, manager
                    FROM `tabBoutique Details`
                    WHERE {query_condition}
                    LIMIT 1
                """, as_dict=True)
                
                if accessible_boutiques:
                    boutique = accessible_boutiques[0]
                    print(f"  📋 Testing edit access to: {boutique.botique_name}")
                    
                    # Test has_permission for this specific document
                    from boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details import has_permission
                    boutique_doc = frappe.get_doc("Boutique Details", boutique.name)
                    
                    can_read = has_permission(boutique_doc, user_email, "read")
                    can_write = has_permission(boutique_doc, user_email, "write")
                    
                    print(f"    ✅ Read access: {can_read}")
                    print(f"    ✅ Write access: {can_write}")
                    
                    if can_read and can_write:
                        print(f"    ✅ User should be able to edit this boutique")
                    else:
                        print(f"    ❌ User lacks edit permissions")
                else:
                    print(f"  ❌ No accessible boutiques found")
            else:
                print(f"  ❌ No boutique access for this user")
            
            print()
            
        except Exception as e:
            print(f"  ❌ Error testing user: {str(e)}")
            print()
        finally:
            # Reset to Administrator
            frappe.set_user("Administrator")

def test_boutique_owner_records():
    """Check if all owners have proper Boutique Owner records"""
    
    print("=== Checking Boutique Owner Records ===\n")
    
    test_users = [
        "owner1@test.com",
        "owner2@test.com", 
        "owner3@test.com"
    ]
    
    for email in test_users:
        if frappe.db.exists("User", {"email": email}):
            owner_records = frappe.get_all("Boutique Owner", 
                filters={"email": email}, 
                fields=["name", "owner_name", "email"])
            
            if owner_records:
                print(f"✅ {email}: Found Boutique Owner record '{owner_records[0].name}'")
            else:
                print(f"❌ {email}: No Boutique Owner record found")
        else:
            print(f"⚠️  {email}: User not found")

def execute():
    """Main execution function"""
    test_boutique_owner_records()
    print()
    test_boutique_edit_access()