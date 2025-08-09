import frappe
from frappe.model.document import Document

class BoutiqueManager(Document):
    def before_insert(self):
        # Auto-assign created_by_owner for Boutique Owners
        current_user = frappe.session.user
        user_roles = frappe.get_roles(current_user)
        
        if "Boutique Owner" in user_roles:
            user_doc = frappe.get_doc("User", current_user)
            owner_list = frappe.get_all(
                "Boutique Owner",
                filters={"email": user_doc.email},
                fields=["name"]
            )
            
            if owner_list:
                self.created_by_owner = owner_list[0].name
            else:
                frappe.throw("No Boutique Owner record found for your user. Contact administrator.")
    
    def after_insert(self):
        self.create_user_if_not_exists()

    def create_user_if_not_exists(self):
        # Check if a user with the same email already exists
        if frappe.db.exists("User", self.email):
            frappe.msgprint(f"User with email {self.email} already exists.")
            return

        # Ensure all required profiles exist
        ensure_boutique_manager_profiles()

        # Create a new user
        user = frappe.get_doc({
            "doctype": "User",
            "email": self.email,
            "first_name": self.manager_name,
            "phone": self.phone_number,
            "send_welcome_email": 1,  # User will get an email to set password
            "enabled": 1,
            "role_profile_name": "Boutique Manager",  # Role Profile
            "module_profile": "Boutique Manager"      # Module Profile
        })

        # Insert user
        user.insert(ignore_permissions=True)

        # Assign Boutique Manager role directly as well
        user.add_roles("Boutique Manager")
        frappe.db.commit()
        
        frappe.msgprint(f"✅ Manager user created successfully with complete Boutique Manager profile!")

def ensure_boutique_manager_profiles():
    """Ensure all Boutique Manager profiles exist in the system"""
    
    # 1. Ensure Role exists
    if not frappe.db.exists("Role", "Boutique Manager"):
        frappe.get_doc({
            "doctype": "Role",
            "role_name": "Boutique Manager",
            "description": "Role for Boutique Managers who manage day-to-day boutique operations"
        }).insert(ignore_permissions=True)
        print("✅ Created Boutique Manager Role")
    
    # 2. Ensure Role Profile exists
    if not frappe.db.exists("Role Profile", "Boutique Manager"):
        role_profile = frappe.get_doc({
            "doctype": "Role Profile",
            "role_profile": "Boutique Manager",
            "roles": [
                {"role": "Boutique Manager"},
                {"role": "Desk User"}  # Required for desk access
            ]
        })
        role_profile.insert(ignore_permissions=True)
        print("✅ Created Boutique Manager Role Profile")
    
    # 3. Ensure Module Profile exists
    if not frappe.db.exists("Module Profile", "Boutique Manager"):
        module_profile = frappe.get_doc({
            "doctype": "Module Profile",
            "module_profile_name": "Boutique Manager",
            "block_modules": [
                # Block modules that managers shouldn't access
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
                {"module": "Utilities"},
                {"module": "Loan Management"},
                {"module": "Agriculture"}
            ]
            # Allow: Boutique Manager, Core (basic desk functions)
        })
        module_profile.insert(ignore_permissions=True)
        print("✅ Created Boutique Manager Module Profile")
    
    frappe.db.commit()

# Keep the old function for backward compatibility
def ensure_boutique_manager_role_exists():
    """Legacy function - use ensure_boutique_manager_profiles() instead"""
    ensure_boutique_manager_profiles()

def has_permission(doc, user=None, permission_type=None):
    """
    Custom permission logic for Boutique Manager
    - Boutique Owners can only see/manage managers they created
    - Admins can see all
    """
    if not user:
        user = frappe.session.user
    
    user_roles = frappe.get_roles(user)
    
    # Admin access
    if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
        return True
    
    # For new document creation, allow if user has Boutique Owner role
    if not doc or doc.is_new():
        return "Boutique Owner" in user_roles
    
    # For existing documents, check if owner created this manager
    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all(
            "Boutique Owner",
            filters={"email": user_doc.email},
            fields=["name"]
        )
        if owner_list and owner_list[0].name == doc.created_by_owner:
            return True
    
    return False
