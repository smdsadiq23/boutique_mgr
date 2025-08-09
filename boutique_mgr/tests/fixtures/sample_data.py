import frappe
from boutique_mgr.tests.utils.test_helpers import TestHelpers

def create_complete_test_environment():
    """Create a complete test environment with all necessary data"""
    
    print("=== Creating Complete Test Environment ===\n")
    
    # Step 1: Create test users with roles
    test_users = [
        ("admin@boutique.test", ["System Manager", "Boutique Admin"], "Test Admin"),
        ("owner1@boutique.test", ["Boutique Owner", "Desk User"], "Test Owner 1"),
        ("owner2@boutique.test", ["Boutique Owner", "Desk User"], "Test Owner 2"),
        ("owner3@boutique.test", ["Boutique Owner", "Desk User"], "Test Owner 3"),
        ("mgr1@boutique.test", ["Boutique Manager", "Desk User"], "Test Manager 1"),
        ("mgr2@boutique.test", ["Boutique Manager", "Desk User"], "Test Manager 2"),
        ("mgr3@boutique.test", ["Boutique Manager", "Desk User"], "Test Manager 3")
    ]
    
    print("Creating test users...")
    for email, roles, name in test_users:
        user = TestHelpers.create_test_user(email, roles, name)
        print(f"  ✅ Created user: {name} ({email}) with roles: {', '.join(roles)}")
    
    # Step 2: Create Boutique Owners
    owners = [
        ("owner1@boutique.test", "Test Owner 1", 3),
        ("owner2@boutique.test", "Test Owner 2", 2), 
        ("owner3@boutique.test", "Test Owner 3", 1)
    ]
    
    print(f"\nCreating boutique owners...")
    for email, name, limit in owners:
        owner = TestHelpers.create_test_boutique_owner(email, name, limit)
        print(f"  ✅ Created owner: {name} with limit: {limit}")
    
    # Step 3: Create Boutique Managers
    managers = [
        ("mgr1@boutique.test", "Test Manager 1", "Test Owner 1"),
        ("mgr2@boutique.test", "Test Manager 2", "Test Owner 2"),
        ("mgr3@boutique.test", "Test Manager 3", "Test Owner 3")
    ]
    
    print(f"\nCreating boutique managers...")
    for email, name, created_by in managers:
        manager = TestHelpers.create_test_boutique_manager(email, name, created_by)
        print(f"  ✅ Created manager: {name} created by: {created_by}")
    
    # Step 4: Create Boutiques
    boutiques = [
        ("Elite Fashion Boutique", "Test Owner 1", "Test Manager 1"),
        ("Trendy Styles", "Test Owner 1", None),
        ("Classic Couture", "Test Owner 2", "Test Manager 2"),
        ("Modern Elegance", "Test Owner 3", "Test Manager 3")
    ]
    
    print(f"\nCreating boutiques...")
    for boutique_name, owner, manager in boutiques:
        boutique = TestHelpers.create_test_boutique(boutique_name, owner, manager)
        print(f"  ✅ Created boutique: {boutique_name} (Owner: {owner}, Manager: {manager or 'None'})")
    
    # Step 5: Create sample customers for each boutique
    print(f"\nCreating sample customers...")
    boutique_list = frappe.get_all("Boutique Details", fields=["name", "botique_name"])
    
    for i, boutique in enumerate(boutique_list, 1):
        for j in range(1, 3):  # 2 customers per boutique
            customer_name = f"Customer {i}-{j}"
            phone = f"98765432{i}{j:02d}"  # Unique phone numbers
            customer = TestHelpers.create_test_customer(
                customer_name, phone, boutique.name, f"customer{i}{j}@test.com"
            )
            print(f"    ✅ Created customer: {customer_name} for {boutique.botique_name}")
    
    # Step 6: Create sample garment types for each boutique
    print(f"\nCreating sample garment types...")
    garment_types = ["Shirt", "Trousers", "Dress", "Blouse", "Suit"]
    
    for boutique in boutique_list:
        for garment_type in garment_types[:2]:  # 2 garment types per boutique
            full_name = f"{boutique.botique_name} {garment_type}"
            garment = TestHelpers.create_test_garment_type(full_name, boutique.name)
            print(f"    ✅ Created garment type: {full_name}")
    
    frappe.db.commit()
    print(f"\n✅ Complete test environment created successfully!")
    
    return {
        "users": len(test_users),
        "owners": len(owners),
        "managers": len(managers),
        "boutiques": len(boutiques),
        "customers": len(boutique_list) * 2,
        "garment_types": len(boutique_list) * 2
    }

def cleanup_test_environment():
    """Clean up all test data"""
    
    print("=== Cleaning Up Test Environment ===\n")
    
    doctypes_to_cleanup = [
        ("Boutique Order", {}),
        ("Customer", {"email": ["like", "%@test.com"]}),
        ("Garment Type", {"garment_type_name": ["like", "%Boutique%"]}),
        ("Boutique Details", {"botique_name": ["like", "%Test%"]}),
        ("Boutique  Manager", {"email": ["like", "%@boutique.test"]}),
        ("Boutique Owner", {"email": ["like", "%@boutique.test"]}),
        ("User", {"email": ["like", "%@boutique.test"]})
    ]
    
    for doctype, filters in doctypes_to_cleanup:
        try:
            records = frappe.get_all(doctype, filters=filters)
            for record in records:
                frappe.delete_doc(doctype, record.name, ignore_permissions=True, force=True)
            print(f"  ✅ Cleaned up {len(records)} {doctype} records")
        except Exception as e:
            print(f"  ⚠️  Error cleaning {doctype}: {str(e)}")
    
    frappe.db.commit()
    print(f"\n✅ Test environment cleanup completed!")

def verify_test_environment():
    """Verify that the test environment is set up correctly"""
    
    print("=== Verifying Test Environment ===\n")
    
    checks = [
        ("Users with @boutique.test emails", "User", {"email": ["like", "%@boutique.test"]}),
        ("Boutique Owners", "Boutique Owner", {}),
        ("Boutique Managers", "Boutique  Manager", {}),
        ("Boutique Details", "Boutique Details", {}),
        ("Test Customers", "Customer", {"email": ["like", "%@test.com"]}),
        ("Garment Types", "Garment Type", {})
    ]
    
    results = {}
    for check_name, doctype, filters in checks:
        count = frappe.db.count(doctype, filters)
        results[check_name] = count
        status = "✅" if count > 0 else "❌"
        print(f"{status} {check_name}: {count}")
    
    print(f"\nTest environment verification completed!")
    return results

def execute():
    """Main execution function"""
    create_complete_test_environment()