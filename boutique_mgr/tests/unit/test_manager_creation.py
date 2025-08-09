import frappe

def test_manager_profile_assignment():
    """Test that manager creation assigns all three profiles correctly"""
    
    print("=== Testing Manager Profile Assignment ===\n")
    
    # Check if profiles exist
    profiles_to_check = [
        ("Role", "Boutique Manager"),
        ("Role Profile", "Boutique Manager"), 
        ("Module Profile", "Boutique Manager")
    ]
    
    print("Checking if required profiles exist:")
    for doctype, name in profiles_to_check:
        exists = frappe.db.exists(doctype, name)
        status = "✅" if exists else "❌"
        print(f"  {status} {doctype}: {name}")
    
    # Check existing manager users
    print(f"\nChecking existing Boutique Manager users:")
    
    managers = frappe.get_all("Boutique  Manager", 
        fields=["name", "manager_name", "email", "created_by_owner"]
    )
    
    for manager in managers:
        print(f"\n--- Manager: {manager.manager_name} ({manager.email}) ---")
        print(f"Created by owner: {manager.created_by_owner}")
        
        # Check if user exists
        if frappe.db.exists("User", {"email": manager.email}):
            user = frappe.get_doc("User", {"email": manager.email})
            
            print(f"User exists: ✅")
            print(f"Role Profile: {user.role_profile_name or 'None'}")
            print(f"Module Profile: {user.module_profile or 'None'}")
            
            # Check roles
            user_roles = [role.role for role in user.roles]
            has_manager_role = "Boutique Manager" in user_roles
            has_desk_user = "Desk User" in user_roles
            
            print(f"Has 'Boutique Manager' role: {'✅' if has_manager_role else '❌'}")
            print(f"Has 'Desk User' role: {'✅' if has_desk_user else '❌'}")
            print(f"All roles: {user_roles}")
            
        else:
            print(f"User exists: ❌")

def simulate_manager_creation():
    """Simulate what happens when an owner creates a manager"""
    
    print(f"\n=== Simulating Manager Creation Process ===")
    
    # Import the function
    from boutique_mgr.boutique_manager.doctype.boutique__manager.boutique__manager import ensure_boutique_manager_profiles
    
    try:
        ensure_boutique_manager_profiles()
        print("✅ Profile creation function executed successfully")
        
        # Show what would be assigned to a new user
        print(f"\n📝 New Manager User would get:")
        print(f"  Role: Boutique Manager")
        print(f"  Role Profile: Boutique Manager")  
        print(f"  Module Profile: Boutique Manager")
        print(f"  Additional Role: Desk User (from Role Profile)")
        
    except Exception as e:
        print(f"❌ Error in profile creation: {str(e)}")

def execute():
    """Main execution function"""
    test_manager_profile_assignment()
    simulate_manager_creation()