import frappe
from frappe.model.document import Document

class GarmentType(Document):
    def validate(self):
        self.auto_assign_boutique() 
    
    def after_insert(self):
        create_garment_type_permissions(self)

    def on_update(self):
        create_garment_type_permissions(self)
    
    def auto_assign_boutique(self):
        """Auto-assign boutique for managers and single-boutique owners"""
        if not self.boutique and not self.flags.ignore_permissions:
            current_user = frappe.session.user
            user_roles = frappe.get_roles(current_user)

            if "System Manager" in user_roles or "Administrator" in user_roles or "Boutique Admin" in user_roles:
                return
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
                        frappe.throw("Please select which boutique this garment type belongs to.")

            if not self.boutique:
                frappe.throw("Boutique must be specified. Contact administrator if you don't have access to any boutiques.")


def create_garment_type_permissions(doc):
    if not doc.boutique:
        return

    owner_email = frappe.get_value(
        "Boutique Owner",
        frappe.get_value("Boutique Details", doc.boutique, "owner"),
        "email"
    )
    owner_user = frappe.db.get_value("User", {"email": owner_email}, "name")

    frappe.db.delete("User Permission", {"allow": "Garment Type", "for_value": doc.name})
    if owner_user:
        frappe.get_doc({
            "doctype": "User Permission",
            "user": owner_user,
            "allow": "Garment Type",
            "for_value": doc.name,
            "apply_to_all_doctypes": 0,
            "applicable_for": "Garment Type"
        }).insert(ignore_permissions=True, ignore_links=True)


@frappe.whitelist()
def get_user_boutique_info():
    """
    Get boutique information for the current user to determine form behavior
    Returns role (owner/manager) and boutique details
    """
    user = frappe.session.user
    user_roles = frappe.get_roles(user)

    if "Boutique Manager" in user_roles:
        user_doc = frappe.get_doc("User", user)
        manager_list = frappe.get_all("Boutique  Manager",
            filters={"email": user_doc.email}, fields=["name"])
        
        if manager_list:
            managed_boutiques = frappe.get_all("Boutique Details",
                filters={"manager": manager_list[0].name}, 
                fields=["name", "botique_name"])
            
            if managed_boutiques:
                return {
                    "role": "manager",
                    "boutique": managed_boutiques[0].name,
                    "boutique_name": managed_boutiques[0].botique_name
                }

    if "Boutique Owner" in user_roles:
        user_doc = frappe.get_doc("User", user)
        owner_list = frappe.get_all("Boutique Owner",
            filters={"email": user_doc.email}, fields=["name"])
        
        if owner_list:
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
