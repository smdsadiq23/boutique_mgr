import frappe

def test_boutique_visibility():
    """Test boutique visibility for different users"""
    
    print("=== Testing Boutique Visibility Restrictions ===\n")
    
    # Test users to check
    test_users = [
        ("owner1@test.com", "Boutique Owner 1"),
        ("owner2@test.com", "Boutique Owner 2"), 
        ("mgr03@test.com", "Boutique Manager")
    ]
    
    # Get all boutiques for reference
    all_boutiques = frappe.get_all("Boutique Details", 
        fields=["name", "botique_name", "owner_name", "manager"])
    
    print(f"Total boutiques in system: {len(all_boutiques)}")
    for boutique in all_boutiques:
        print(f"  - {boutique.botique_name} (Owner: {boutique.owner_name}, Manager: {boutique.manager})")
    
    print(f"\n" + "="*60)
    
    # Test each user's visibility
    for user_email, user_desc in test_users:
        print(f"\n🔍 Testing visibility for: {user_desc} ({user_email})")
        
        if not frappe.db.exists("User", {"email": user_email}):
            print(f"  ❌ User not found")
            continue
        
        try:
            # Switch to test user context
            frappe.set_user(user_email)
            
            # Test permission query function
            from boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details import get_permission_query_conditions
            
            query_condition = get_permission_query_conditions(user_email)
            print(f"  📋 Query condition: {query_condition}")
            
            # Get visible boutiques for this user
            if query_condition:
                if query_condition == "1 = 0":
                    visible_boutiques = []
                else:
                    # Execute query with condition
                    visible_boutiques = frappe.db.sql(f"""
                        SELECT name, botique_name, owner_name, manager
                        FROM `tabBoutique Details`
                        WHERE {query_condition}
                    """, as_dict=True)
            else:
                # No restrictions - admin user
                visible_boutiques = frappe.get_all("Boutique Details",
                    fields=["name", "botique_name", "owner_name", "manager"])
            
            print(f"  👀 Can see {len(visible_boutiques)} boutiques:")
            for boutique in visible_boutiques:
                print(f"    ✅ {boutique.botique_name}")
            
            if len(visible_boutiques) == 0:
                print(f"    ❌ No boutiques visible")
            
            # Test other doctypes
            test_related_visibility(user_email, user_desc)
            
        except Exception as e:
            print(f"  ❌ Error testing user: {str(e)}")
        finally:
            # Reset to Administrator
            frappe.set_user("Administrator")

def test_related_visibility(user_email, user_desc):
    """Test visibility of related doctypes"""
    
    try:
        # Test Customer visibility
        customers = frappe.get_all("Customer", fields=["name", "customer_name", "boutique"])
        print(f"  👥 Can see {len(customers)} customers")
        
        # Test Boutique Order visibility  
        orders = frappe.get_all("Boutique Order", fields=["name", "order_number", "boutique"])
        print(f"  📦 Can see {len(orders)} orders")
        
        # Test Garment Type visibility
        garment_types = frappe.get_all("Garment Type", fields=["name", "garment_type_name", "boutique"])
        print(f"  👕 Can see {len(garment_types)} garment types")
        
    except Exception as e:
        print(f"  ⚠️  Error testing related doctypes: {str(e)}")

def check_current_permissions():
    """Check current permission setup"""
    
    print(f"\n=== Current Permission Setup Check ===")
    
    # Check if hooks are properly configured
    from boutique_mgr.hooks import permission_query_conditions
    
    print(f"📋 Configured permission query conditions:")
    for doctype, function in permission_query_conditions.items():
        print(f"  - {doctype}: {function}")
    
    print(f"\n💡 Expected behavior:")
    print(f"  - Boutique Owners: See only their own boutiques + related data")
    print(f"  - Boutique Managers: See only boutiques they manage + related data")
    print(f"  - Admins: See all data without restrictions")

def execute():
    """Main execution function"""
    check_current_permissions()
    test_boutique_visibility()