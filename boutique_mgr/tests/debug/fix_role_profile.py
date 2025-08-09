import frappe

def fix_boutique_manager_role_profile():
    """Add Desk User role to Boutique Manager Role Profile"""
    
    role_profile = frappe.get_doc("Role Profile", "Boutique Manager")
    
    # Check if Desk User is already in the profile
    existing_roles = [role.role for role in role_profile.roles]
    
    if "Desk User" not in existing_roles:
        role_profile.append("roles", {"role": "Desk User"})
        role_profile.save(ignore_permissions=True)
        frappe.db.commit()
        print("✅ Added Desk User to Boutique Manager Role Profile")
    else:
        print("ℹ️  Desk User already exists in Role Profile")
    
    # Show current roles in profile
    role_profile.reload()
    print(f"Current roles in Boutique Manager Role Profile:")
    for role in role_profile.roles:
        print(f"  - {role.role}")

def execute():
    fix_boutique_manager_role_profile()