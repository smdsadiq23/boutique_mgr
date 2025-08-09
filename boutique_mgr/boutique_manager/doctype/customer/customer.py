import frappe
from frappe.model.document import Document

class Customer(Document):
    def validate(self):
        self.validate_phone_number()  # Added phone validation
        self.auto_assign_boutique()  # Auto-assign boutique for managers/owners

    def after_insert(self):
        create_customer_permissions(self)

    def on_update(self):
        create_customer_permissions(self)

    def validate_phone_number(self):
        if self.phone_number:
            if not self.phone_number.isdigit():
                frappe.throw("Phone number must contain only digits.")
            if len(self.phone_number) != 10 or self.phone_number[0] not in "6789":
                frappe.throw("Please enter a valid 10-digit Indian phone number starting with 6-9")
    
    def auto_assign_boutique(self):
        """Auto-assign boutique for managers and single-boutique owners"""
        if not self.boutique and not self.flags.ignore_permissions:
            current_user = frappe.session.user
            user_roles = frappe.get_roles(current_user)
            
            # Skip for admin users
            if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
                return
            
            # For managers: auto-assign their boutique
            if "Boutique Manager" in user_roles:
                user_doc = frappe.get_doc("User", current_user)
                manager_list = frappe.get_all("Boutique  Manager",
                    filters={"email": user_doc.email}, fields=["name"])
                
                if manager_list:
                    managed_boutiques = frappe.get_all("Boutique Details",
                        filters={"manager": manager_list[0].name}, 
                        fields=["name"])
                    
                    if managed_boutiques:
                        self.boutique = managed_boutiques[0].name
                        return
            
            # For owners: auto-assign if they have only one boutique
            if "Boutique Owner" in user_roles:
                user_doc = frappe.get_doc("User", current_user)
                owner_list = frappe.get_all("Boutique Owner",
                    filters={"email": user_doc.email}, fields=["name"])
                
                if owner_list:
                    owned_boutiques = frappe.get_all("Boutique Details",
                        filters={"owner_name": owner_list[0].name},
                        fields=["name"])
                    
                    if len(owned_boutiques) == 1:
                        self.boutique = owned_boutiques[0].name
                        return
                    elif len(owned_boutiques) > 1:
                        frappe.throw("Please select which boutique this customer belongs to.")
            
            # If we reach here and boutique is still not set, throw error
            if not self.boutique:
                frappe.throw("Boutique must be specified. Contact administrator if you don't have access to any boutiques.")


def create_customer_permissions(doc):
    if not doc.boutique:
        return

    owner_email = frappe.get_value(
        "Boutique Owner", frappe.get_value("Boutique Details", doc.boutique, "owner"), "email"
    )
    owner_user = frappe.db.get_value("User", {"email": owner_email}, "name")

    # Delete old permissions for this customer
    frappe.db.delete("User Permission", {"allow": "Customer", "for_value": doc.name})

    # Assign permissions for owner only (manager removed)
    if owner_user:
        frappe.get_doc({
            "doctype": "User Permission",
            "user": owner_user,
            "allow": "Customer",
            "for_value": doc.name,
            "apply_to_all_doctypes": 0,
            "applicable_for": "Customer"
        }).insert(ignore_permissions=True, ignore_links=True)


@frappe.whitelist()
def get_user_boutique_info():
    """
    Get boutique information for the current user to determine form behavior
    Returns role (owner/manager) and boutique details
    """
    user = frappe.session.user
    user_roles = frappe.get_roles(user)
    
    # Check if user is a manager
    if "Boutique Manager" in user_roles:
        user_doc = frappe.get_doc("User", user)
        manager_list = frappe.get_all("Boutique  Manager",
            filters={"email": user_doc.email}, fields=["name"])
        
        if manager_list:
            # Find boutique assigned to this manager
            managed_boutiques = frappe.get_all("Boutique Details",
                filters={"manager": manager_list[0].name}, 
                fields=["name", "botique_name"])
            
            if managed_boutiques:
                return {
                    "role": "manager",
                    "boutique": managed_boutiques[0].name,
                    "boutique_name": managed_boutiques[0].botique_name
                }
    
    # Check if user is an owner
    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all("Boutique Owner",
            filters={"email": user_doc.email}, fields=["name"])
        
        if owner_list:
            # Find boutiques owned by this owner
            owned_boutiques = frappe.get_all("Boutique Details",
                filters={"owner_name": owner_list[0].name},
                fields=["name", "botique_name"])
            
            if owned_boutiques:
                return {
                    "role": "owner",
                    "boutique_count": len(owned_boutiques),
                    "boutique": owned_boutiques[0].name if len(owned_boutiques) == 1 else None,
                    "boutique_name": owned_boutiques[0].botique_name if len(owned_boutiques) == 1 else None,
                    "owner_name": owner_list[0].name,
                    "boutiques": owned_boutiques
                }
    
    return None
