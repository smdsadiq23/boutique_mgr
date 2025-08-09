import frappe
from contextlib import contextmanager

class TestHelpers:
    """Common helper functions for tests"""
    
    @staticmethod
    def create_test_user(email, roles=None, first_name="Test User"):
        """Create a test user with specified roles"""
        if roles is None:
            roles = ["Desk User"]
        
        if frappe.db.exists("User", {"email": email}):
            user = frappe.get_doc("User", {"email": email})
        else:
            user = frappe.get_doc({
                "doctype": "User",
                "email": email,
                "first_name": first_name,
                "enabled": 1,
                "send_welcome_email": 0
            })
            user.insert(ignore_permissions=True)
        
        # Add roles
        for role in roles:
            if not frappe.db.exists("Has Role", {"parent": user.name, "role": role}):
                user.add_roles(role)
        
        return user
    
    @staticmethod
    def create_test_boutique_owner(email, owner_name, boutique_limit=5):
        """Create a test boutique owner"""
        if not frappe.db.exists("Boutique Owner", {"email": email}):
            owner = frappe.get_doc({
                "doctype": "Boutique Owner",
                "owner_name": owner_name,
                "email": email,
                "phone_number": "9876543210",
                "boutique_limit": boutique_limit
            })
            owner.insert(ignore_permissions=True)
            return owner
        else:
            return frappe.get_doc("Boutique Owner", {"email": email})
    
    @staticmethod
    def create_test_boutique_manager(email, manager_name, created_by_owner=None):
        """Create a test boutique manager"""
        if not frappe.db.exists("Boutique  Manager", {"email": email}):
            manager = frappe.get_doc({
                "doctype": "Boutique  Manager",
                "manager_name": manager_name,
                "email": email,
                "phone_number": "9876543210",
                "created_by_owner": created_by_owner
            })
            manager.insert(ignore_permissions=True)
            return manager
        else:
            return frappe.get_doc("Boutique  Manager", {"email": email})
    
    @staticmethod
    def create_test_boutique(boutique_name, owner_name, manager=None):
        """Create a test boutique"""
        if not frappe.db.exists("Boutique Details", {"botique_name": boutique_name}):
            boutique = frappe.get_doc({
                "doctype": "Boutique Details",
                "botique_name": boutique_name,
                "owner_name": owner_name,
                "manager": manager,
                "address": "Test Address",
                "phone_number": "9876543210"
            })
            boutique.insert(ignore_permissions=True)
            return boutique
        else:
            return frappe.get_doc("Boutique Details", {"botique_name": boutique_name})
    
    @staticmethod
    def create_test_customer(customer_name, phone_number, boutique, email=None):
        """Create a test customer"""
        unique_name = f"{customer_name}-{phone_number}"
        if not frappe.db.exists("Customer", unique_name):
            customer = frappe.get_doc({
                "doctype": "Customer",
                "customer_name": customer_name,
                "phone_number": phone_number,
                "email": email or f"{phone_number}@test.com",
                "boutique": boutique,
                "address": "Test Address"
            })
            customer.insert(ignore_permissions=True)
            return customer
        else:
            return frappe.get_doc("Customer", unique_name)
    
    @staticmethod
    def create_test_garment_type(garment_type_name, boutique):
        """Create a test garment type"""
        if not frappe.db.exists("Garment Type", {"garment_type_name": garment_type_name}):
            garment_type = frappe.get_doc({
                "doctype": "Garment Type",
                "garment_type_name": garment_type_name,
                "boutique": boutique
            })
            garment_type.insert(ignore_permissions=True)
            return garment_type
        else:
            return frappe.get_doc("Garment Type", {"garment_type_name": garment_type_name})
    
    @staticmethod
    @contextmanager
    def switch_user(user_email):
        """Context manager to temporarily switch to a different user"""
        original_user = frappe.session.user
        try:
            frappe.set_user(user_email)
            yield
        finally:
            frappe.set_user(original_user)
    
    @staticmethod
    def cleanup_test_data(doctype, filters=None):
        """Clean up test data for a specific doctype"""
        if filters is None:
            filters = {}
        
        records = frappe.get_all(doctype, filters=filters)
        for record in records:
            frappe.delete_doc(doctype, record.name, ignore_permissions=True, force=True)
        
        frappe.db.commit()
    
    @staticmethod
    def get_user_permissions(user, doctype=None):
        """Get all user permissions for a user"""
        filters = {"user": user}
        if doctype:
            filters["allow"] = doctype
        
        return frappe.get_all("User Permission", 
            filters=filters, 
            fields=["allow", "for_value", "applicable_for"])
    
    @staticmethod
    def verify_user_roles(user_email, expected_roles):
        """Verify that a user has the expected roles"""
        user_roles = frappe.get_roles(user_email)
        missing_roles = set(expected_roles) - set(user_roles)
        extra_roles = set(user_roles) - set(expected_roles) - {"All", "Guest"}  # Ignore default roles
        
        return {
            "has_all_required": len(missing_roles) == 0,
            "missing_roles": list(missing_roles),
            "extra_roles": list(extra_roles),
            "current_roles": user_roles
        }
    
    @staticmethod
    def print_test_results(test_name, results):
        """Print formatted test results"""
        print(f"\n=== {test_name} ===")
        if isinstance(results, dict):
            for key, value in results.items():
                if isinstance(value, (list, dict)):
                    print(f"{key}: {value}")
                else:
                    status = "✅" if value else "❌"
                    print(f"{status} {key}: {value}")
        elif isinstance(results, list):
            for i, result in enumerate(results, 1):
                print(f"{i}. {result}")
        else:
            print(f"Result: {results}")

def execute():
    """Demo function showing helper usage"""
    print("Test Helpers Module - Available helper functions:")
    print("- create_test_user")
    print("- create_test_boutique_owner") 
    print("- create_test_boutique_manager")
    print("- create_test_boutique")
    print("- create_test_customer")
    print("- create_test_garment_type")
    print("- switch_user (context manager)")
    print("- cleanup_test_data")
    print("- get_user_permissions")
    print("- verify_user_roles")
    print("- print_test_results")