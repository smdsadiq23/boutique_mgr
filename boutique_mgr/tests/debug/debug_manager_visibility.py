import frappe

def debug_manager_data():
    """Debug manager data to understand visibility issue"""
    
    print("=== Debugging Manager Data ===\n")
    
    # Check manager records
    managers = frappe.get_all("Boutique  Manager", 
        fields=["name", "manager_name", "email", "created_by_owner"])
    
    print(f"Manager records in system:")
    for mgr in managers:
        print(f"  ID: {mgr.name}")
        print(f"  Name: {mgr.manager_name}")
        print(f"  Email: {mgr.email}")
        print(f"  Created by: {mgr.created_by_owner}")
        print(f"  ---")
    
    # Check boutique assignments
    boutiques = frappe.get_all("Boutique Details",
        fields=["name", "botique_name", "owner_name", "manager"])
    
    print(f"\nBoutique manager assignments:")
    for boutique in boutiques:
        print(f"  {boutique.botique_name}: Manager = '{boutique.manager}'")
    
    # Test specific manager lookup
    test_email = "mgr03@test.com"
    print(f"\nTesting manager lookup for: {test_email}")
    
    manager_list = frappe.get_all("Boutique  Manager",
        filters={"email": test_email}, fields=["name", "manager_name"])
    
    if manager_list:
        manager_record = manager_list[0]
        print(f"  Found manager record: {manager_record.name} ({manager_record.manager_name})")
        
        # Check which boutiques this manager is assigned to
        managed_boutiques = frappe.get_all("Boutique Details",
            filters={"manager": manager_record.name},
            fields=["name", "botique_name"])
        
        print(f"  Boutiques managed by this manager: {len(managed_boutiques)}")
        for boutique in managed_boutiques:
            print(f"    - {boutique.botique_name}")
    else:
        print(f"  ❌ No manager record found for {test_email}")

def fix_manager_assignments():
    """Fix manager assignments in boutiques"""
    
    print(f"\n=== Fixing Manager Assignments ===")
    
    # Get all boutiques and check their manager assignments
    boutiques = frappe.get_all("Boutique Details", 
        fields=["name", "botique_name", "manager"])
    
    updates_made = 0
    
    for boutique in boutiques:
        current_manager = boutique.manager
        print(f"\nChecking boutique: {boutique.botique_name}")
        print(f"  Current manager field: '{current_manager}'")
        
        # Check if this manager ID exists
        if current_manager and not frappe.db.exists("Boutique  Manager", current_manager):
            print(f"  ❌ Manager '{current_manager}' not found in Boutique Manager records")
            
            # Try to find the correct manager
            if current_manager.lower().startswith("manager"):
                # Try to match by name pattern
                potential_managers = frappe.get_all("Boutique  Manager",
                    filters={"manager_name": ["like", f"%{current_manager}%"]},
                    fields=["name", "manager_name"])
                
                if potential_managers:
                    correct_manager = potential_managers[0]
                    print(f"  🔧 Found potential match: {correct_manager.name} ({correct_manager.manager_name})")
                    
                    # Update the boutique
                    frappe.db.set_value("Boutique Details", boutique.name, 
                                      "manager", correct_manager.name)
                    updates_made += 1
                    print(f"  ✅ Updated manager assignment")
        else:
            print(f"  ✅ Manager assignment looks correct")
    
    if updates_made > 0:
        frappe.db.commit()
        print(f"\n✅ Made {updates_made} manager assignment corrections")
    else:
        print(f"\n✅ All manager assignments are correct")

def execute():
    """Main execution function"""
    debug_manager_data()
    fix_manager_assignments()