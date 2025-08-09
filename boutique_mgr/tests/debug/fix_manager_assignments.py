import frappe

def fix_unassigned_managers():
    """Fix unassigned managers by assigning them to appropriate boutiques"""
    
    print("=== Fixing Unassigned Managers ===")
    
    # Specific fix for manager03 - assign to Boutique4 (Owner 2's boutique)
    boutiques = frappe.get_all('Boutique Details', filters={'owner_name': 'Owner 2'}, 
                              fields=['name', 'botique_name', 'manager'])
    
    print('Owner 2 boutiques:')
    for b in boutiques:
        print(f'  {b.botique_name}: Manager = {b.manager}')
    
    # Assign manager03 to Boutique4 (replace Manager04)
    frappe.db.set_value('Boutique Details', 'Boutique4', 'manager', 'manager03')
    print('✅ Assigned manager03 to Boutique4')
    
    frappe.db.commit()
    print("✅ Manager assignment fixes completed")

def execute():
    """Main execution function"""
    fix_unassigned_managers()