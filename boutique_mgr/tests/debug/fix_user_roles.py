import frappe

def check_and_fix_user_roles():
    """Check and fix user roles for boutique owners"""
    
    # Get all Boutique Owner records
    owners = frappe.get_all("Boutique Owner", fields=["name", "email", "owner_name"])
    
    print(f"Found {len(owners)} Boutique Owner records:")
    
    for owner in owners:
        print(f"\n--- Checking Owner: {owner.owner_name} ({owner.email}) ---")
        
        # Check if user exists
        if not frappe.db.exists("User", {"email": owner.email}):
            print(f"❌ User not found for email: {owner.email}")
            continue
            
        # Get user roles
        user_roles = frappe.get_roles(owner.email)
        print(f"Current roles: {user_roles}")
        
        # Check if Boutique Owner role is assigned
        if "Boutique Owner" not in user_roles:
            print(f"🔧 Adding 'Boutique Owner' role to user: {owner.email}")
            try:
                user_doc = frappe.get_doc("User", {"email": owner.email})
                user_doc.add_roles("Boutique Owner")
                frappe.db.commit()
                print(f"✅ Successfully added 'Boutique Owner' role")
            except Exception as e:
                print(f"❌ Error adding role: {str(e)}")
        else:
            print(f"✅ User already has 'Boutique Owner' role")
    
    print(f"\n--- Checking specific user: owner1@test.com ---")
    
    # Check the specific user mentioned in the error
    if frappe.db.exists("User", {"email": "owner1@test.com"}):
        user_roles = frappe.get_roles("owner1@test.com") 
        print(f"owner1@test.com roles: {user_roles}")
        
        # Check permissions on Boutique Details
        permissions = frappe.get_all("DocPerm", 
            filters={"parent": "Boutique Details", "role": "Boutique Owner"},
            fields=["role", "read", "write", "create", "delete", "if_owner"]
        )
        print(f"Boutique Details permissions for Boutique Owner role: {permissions}")
        
    else:
        print("❌ User owner1@test.com not found")

def execute():
    """Main execution function"""
    check_and_fix_user_roles()