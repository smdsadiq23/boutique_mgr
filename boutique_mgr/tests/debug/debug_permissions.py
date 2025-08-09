import frappe

def debug_boutique_permissions():
    """Debug permissions for Boutique Details creation"""
    
    # Test specific user
    test_user = "owner2@test.com"
    
    print(f"=== Debugging Permissions for {test_user} ===\n")
    
    # Check if user exists
    if not frappe.db.exists("User", {"email": test_user}):
        print(f"❌ User {test_user} does not exist")
        return
    
    # Get user roles
    roles = frappe.get_roles(test_user)
    print(f"User roles: {roles}")
    
    # Check DocType permissions
    permissions = frappe.get_all("DocPerm", 
        filters={"parent": "Boutique Details"},
        fields=["role", "read", "write", "create", "delete", "if_owner", "permlevel"]
    )
    
    print(f"\nBoutique Details permissions:")
    for perm in permissions:
        if perm.role in roles:
            print(f"  ✅ {perm.role}: create={perm.create}, read={perm.read}, write={perm.write}, delete={perm.delete}, if_owner={perm.if_owner}")
        else:
            print(f"  ❌ {perm.role}: (not assigned to user)")
    
    # Check User Permissions
    user_perms = frappe.get_all("User Permission",
        filters={"user": test_user, "allow": "Boutique Details"},
        fields=["for_value", "applicable_for"]
    )
    
    print(f"\nUser Permissions for {test_user}:")
    if user_perms:
        for perm in user_perms:
            print(f"  - Can access Boutique Details: {perm.for_value} (applicable for: {perm.applicable_for})")
    else:
        print("  No specific User Permissions found")
    
    # Check existing boutiques for this owner
    boutique_owner_record = frappe.get_all("Boutique Owner", 
        filters={"email": test_user}, 
        fields=["name", "owner_name", "boutique_limit"]
    )
    
    if boutique_owner_record:
        owner = boutique_owner_record[0]
        print(f"\nBoutique Owner Record: {owner.owner_name} (limit: {owner.boutique_limit})")
        
        existing_boutiques = frappe.get_all("Boutique Details",
            filters={"owner_name": owner.name},
            fields=["name", "botique_name", "owner_name"]
        )
        
        print(f"Existing boutiques ({len(existing_boutiques)}):")
        for boutique in existing_boutiques:
            print(f"  - {boutique.botique_name} ({boutique.name})")
            
        remaining = int(owner.boutique_limit) - len(existing_boutiques)
        print(f"Remaining boutique limit: {remaining}")
        
    else:
        print(f"\n❌ No Boutique Owner record found for {test_user}")
    
    # Test permission check
    print(f"\n=== Testing Permission Check ===")
    try:
        # Switch to the test user context
        frappe.set_user(test_user)
        
        # Try to check create permission
        can_create = frappe.has_permission("Boutique Details", "create")
        print(f"Can create Boutique Details: {can_create}")
        
        if not can_create:
            print("❌ Permission denied - investigating...")
            
            # Check specific permission conditions
            doc = frappe.new_doc("Boutique Details")
            doc.botique_name = "Test Boutique"
            doc.owner_name = owner.name if 'owner' in locals() else None
            
            try:
                doc.check_permission("create")
                print("✅ Permission check passed for new document")
            except frappe.PermissionError as e:
                print(f"❌ Permission check failed: {str(e)}")
        
    except Exception as e:
        print(f"❌ Error during permission test: {str(e)}")
    finally:
        # Reset to Administrator
        frappe.set_user("Administrator")

def execute():
    """Main execution function"""
    debug_boutique_permissions()