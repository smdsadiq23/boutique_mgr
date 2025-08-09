import frappe

def update_existing_manager_users():
    """Update existing manager users with proper profiles"""
    
    print("=== Updating Existing Manager Users ===\n")
    
    # Get all managers
    managers = frappe.get_all("Boutique  Manager", 
        fields=["name", "manager_name", "email", "created_by_owner"]
    )
    
    updated_count = 0
    
    for manager in managers:
        print(f"Processing Manager: {manager.manager_name} ({manager.email})")
        
        # Check if user exists
        if frappe.db.exists("User", {"email": manager.email}):
            user = frappe.get_doc("User", {"email": manager.email})
            
            needs_update = False
            
            # Update Role Profile if missing
            if not user.role_profile_name or user.role_profile_name != "Boutique Manager":
                user.role_profile_name = "Boutique Manager"
                needs_update = True
                print(f"  📝 Setting Role Profile: Boutique Manager")
            
            # Update Module Profile if missing  
            if not user.module_profile or user.module_profile != "Boutique Manager":
                user.module_profile = "Boutique Manager"
                needs_update = True
                print(f"  📝 Setting Module Profile: Boutique Manager")
            
            # Ensure Boutique Manager role is assigned
            user_roles = [role.role for role in user.roles]
            if "Boutique Manager" not in user_roles:
                user.add_roles("Boutique Manager")
                needs_update = True
                print(f"  👤 Adding Role: Boutique Manager")
            
            # Ensure Desk User role is assigned
            if "Desk User" not in user_roles:
                user.add_roles("Desk User")
                needs_update = True
                print(f"  👤 Adding Role: Desk User")
            
            if needs_update:
                user.save(ignore_permissions=True)
                updated_count += 1
                print(f"  ✅ Updated user successfully")
            else:
                print(f"  ℹ️  User already has correct profiles")
                
        else:
            print(f"  ❌ User does not exist - will be created on next manager save")
    
    frappe.db.commit()
    print(f"\n✅ Updated {updated_count} manager users")

def verify_manager_profiles():
    """Verify all managers have correct profiles after update"""
    
    print(f"\n=== Verification Results ===")
    
    managers = frappe.get_all("Boutique  Manager", 
        fields=["name", "manager_name", "email"]
    )
    
    all_correct = True
    
    for manager in managers:
        if frappe.db.exists("User", {"email": manager.email}):
            user = frappe.get_doc("User", {"email": manager.email})
            
            checks = [
                ("Role Profile", user.role_profile_name == "Boutique Manager"),
                ("Module Profile", user.module_profile == "Boutique Manager"),
                ("Has Boutique Manager Role", "Boutique Manager" in [r.role for r in user.roles]),
                ("Has Desk User Role", "Desk User" in [r.role for r in user.roles])
            ]
            
            status = "✅" if all(check[1] for check in checks) else "❌"
            print(f"{status} {manager.manager_name}:")
            
            for check_name, check_result in checks:
                check_status = "✅" if check_result else "❌"
                print(f"    {check_status} {check_name}")
            
            if not all(check[1] for check in checks):
                all_correct = False
    
    if all_correct:
        print(f"\n🎉 All manager users have correct profiles!")
    else:
        print(f"\n⚠️  Some manager users still need fixing")

def execute():
    """Main execution function"""
    update_existing_manager_users()
    verify_manager_profiles()