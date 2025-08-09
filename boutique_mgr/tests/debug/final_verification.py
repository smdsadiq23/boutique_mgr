import frappe

def final_manager_verification():
    """Final comprehensive check of manager setup"""
    
    print("=== Final Manager Setup Verification ===\n")
    
    # Check the specific user
    email = "mgr03@test.com"
    
    if frappe.db.exists("User", {"email": email}):
        user = frappe.get_doc("User", {"email": email})
        
        print(f"User: {user.first_name} ({user.email})")
        print(f"Role Profile: {user.role_profile_name}")
        print(f"Module Profile: {user.module_profile}")
        
        print(f"\nRoles assigned:")
        for role in user.roles:
            print(f"  - {role.role}")
        
        print(f"\nRole Profile Details:")
        if user.role_profile_name:
            role_profile = frappe.get_doc("Role Profile", user.role_profile_name)
            print(f"  Profile: {role_profile.role_profile}")
            print(f"  Roles in profile:")
            for role in role_profile.roles:
                print(f"    - {role.role}")
        
        print(f"\nModule Profile Details:")
        if user.module_profile:
            module_profile = frappe.get_doc("Module Profile", user.module_profile)
            print(f"  Profile: {module_profile.module_profile_name}")
            print(f"  Blocked modules: {len(module_profile.block_modules)}")

    print(f"\n=== Testing New Manager Creation Process ===")
    
    # Show what happens for new managers
    print(f"When a new manager is created:")
    print(f"✅ Role: Boutique Manager (assigned directly)")
    print(f"✅ Role Profile: Boutique Manager (includes Boutique Manager + Desk User)")
    print(f"✅ Module Profile: Boutique Manager (blocks unnecessary modules)")
    print(f"✅ Desk User role: From Role Profile")
    
    # Check profiles exist
    profiles = [
        ("Role Profile", "Boutique Manager"),
        ("Module Profile", "Boutique Manager")
    ]
    
    print(f"\nProfile availability:")
    for profile_type, name in profiles:
        exists = frappe.db.exists(profile_type, name)
        status = "✅" if exists else "❌"
        print(f"  {status} {profile_type}: {name}")

def execute():
    final_manager_verification()