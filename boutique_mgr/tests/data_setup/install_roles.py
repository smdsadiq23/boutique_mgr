import frappe

def create_boutique_roles():
    """Create required roles for the boutique management system"""
    
    roles_to_create = [
        {
            "role_name": "Boutique Owner",
            "description": "Role for Boutique Owners who can manage their own boutiques"
        },
        {
            "role_name": "Boutique Manager", 
            "description": "Role for Boutique Managers who manage day-to-day operations"
        },
        {
            "role_name": "Boutique Admin",
            "description": "Administrative role for managing all boutique operations"
        }
    ]
    
    for role_data in roles_to_create:
        if not frappe.db.exists("Role", role_data["role_name"]):
            try:
                role_doc = frappe.get_doc({
                    "doctype": "Role", 
                    "role_name": role_data["role_name"],
                    "description": role_data["description"]
                })
                role_doc.insert(ignore_permissions=True)
                frappe.db.commit()
                print(f"✅ Created role: {role_data['role_name']}")
            except Exception as e:
                print(f"❌ Error creating role {role_data['role_name']}: {str(e)}")
        else:
            print(f"ℹ️  Role already exists: {role_data['role_name']}")

def execute():
    """Main execution function"""
    create_boutique_roles()
    create_boutique_profiles()

def create_boutique_profiles():
    """Create Role Profiles and Module Profiles for boutique system"""
    
    # Create Boutique Owner Role Profile
    if not frappe.db.exists("Role Profile", "Boutique Owner"):
        try:
            role_profile = frappe.get_doc({
                "doctype": "Role Profile",
                "role_profile": "Boutique Owner",
                "roles": [
                    {"role": "Boutique Owner"},
                    {"role": "Desk User"}
                ]
            })
            role_profile.insert(ignore_permissions=True)
            frappe.db.commit()
            print("✅ Created Boutique Owner Role Profile")
        except Exception as e:
            print(f"❌ Error creating Boutique Owner Role Profile: {str(e)}")
    else:
        print("ℹ️  Boutique Owner Role Profile already exists")

    # Create Boutique Manager Role Profile
    if not frappe.db.exists("Role Profile", "Boutique Manager"):
        try:
            role_profile = frappe.get_doc({
                "doctype": "Role Profile", 
                "role_profile": "Boutique Manager",
                "roles": [
                    {"role": "Boutique Manager"},
                    {"role": "Desk User"}
                ]
            })
            role_profile.insert(ignore_permissions=True)
            frappe.db.commit()
            print("✅ Created Boutique Manager Role Profile")
        except Exception as e:
            print(f"❌ Error creating Boutique Manager Role Profile: {str(e)}")
    else:
        print("ℹ️  Boutique Manager Role Profile already exists")

    # Create Boutique Manager Module Profile
    if not frappe.db.exists("Module Profile", "Boutique Manager"):
        try:
            module_profile = frappe.get_doc({
                "doctype": "Module Profile",
                "module_profile_name": "Boutique Manager",
                "block_modules": [
                    {"module": "Accounts"},
                    {"module": "Assets"},
                    {"module": "Buying"},
                    {"module": "CRM"},
                    {"module": "HR"},
                    {"module": "Manufacturing"},
                    {"module": "Payroll"},
                    {"module": "Projects"},
                    {"module": "Quality Management"},
                    {"module": "Selling"},
                    {"module": "Stock"},
                    {"module": "Support"},
                    {"module": "Website"},
                    {"module": "Integrations"},
                    {"module": "Utilities"}
                ]
            })
            module_profile.insert(ignore_permissions=True)
            frappe.db.commit()
            print("✅ Created Boutique Manager Module Profile")
        except Exception as e:
            print(f"❌ Error creating Boutique Manager Module Profile: {str(e)}")
    else:
        print("ℹ️  Boutique Manager Module Profile already exists")