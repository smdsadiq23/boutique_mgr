import frappe

def clean_user_permissions():
    """Clean up problematic User Permissions for Boutique Details"""
    
    print("=== Cleaning User Permissions ===")
    
    # Remove User Permissions for Boutique Details creation
    # Keep permissions for other doctypes
    user_perms = frappe.get_all("User Permission",
        filters={
            "allow": "Boutique Details",
            "applicable_for": "Boutique Details"
        },
        fields=["name", "user", "for_value"]
    )
    
    print(f"Found {len(user_perms)} User Permissions for Boutique Details creation")
    
    for perm in user_perms:
        print(f"Removing permission: User {perm.user} -> Boutique Details: {perm.for_value}")
        frappe.delete_doc("User Permission", perm.name, ignore_permissions=True)
    
    frappe.db.commit()
    print("✅ Cleaned up User Permissions for Boutique Details creation")
    
    # Show remaining permissions
    remaining_perms = frappe.get_all("User Permission",
        filters={"allow": "Boutique Details"},
        fields=["user", "for_value", "applicable_for"]
    )
    
    print(f"\nRemaining User Permissions for other doctypes: {len(remaining_perms)}")
    for perm in remaining_perms:
        print(f"  {perm.user} -> {perm.for_value} (for: {perm.applicable_for})")

def test_boutique_creation():
    """Test boutique creation for owner2@test.com"""
    
    print("\n=== Testing Boutique Creation ===")
    
    test_user = "owner2@test.com"
    
    try:
        # Switch to test user
        frappe.set_user(test_user)
        
        # Check permission
        can_create = frappe.has_permission("Boutique Details", "create")
        print(f"Can {test_user} create Boutique Details: {can_create}")
        
        if can_create:
            # Get owner record
            owner_list = frappe.get_all("Boutique Owner", 
                filters={"email": test_user},
                fields=["name", "owner_name", "boutique_limit"]
            )
            
            if owner_list:
                owner = owner_list[0]
                existing_count = frappe.db.count("Boutique Details", {"owner_name": owner.name})
                remaining = int(owner.boutique_limit) - existing_count
                
                print(f"Owner: {owner.owner_name}")
                print(f"Existing boutiques: {existing_count}")
                print(f"Boutique limit: {owner.boutique_limit}")
                print(f"Remaining: {remaining}")
                
                if remaining > 0:
                    print("✅ Should be able to create new boutique")
                else:
                    print("❌ Boutique limit reached")
            else:
                print("❌ Owner record not found")
        
    except Exception as e:
        print(f"❌ Error during test: {str(e)}")
    finally:
        # Reset to Administrator
        frappe.set_user("Administrator")

def execute():
    """Main execution function"""
    clean_user_permissions()
    test_boutique_creation()