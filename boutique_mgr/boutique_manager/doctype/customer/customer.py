import frappe
from frappe.model.document import Document

class Customer(Document):
    def after_insert(self):
        create_customer_permissions(self)

    def on_update(self):
        create_customer_permissions(self)

def create_customer_permissions(doc):
    # Ensure boutique is assigned
    if not doc.boutique:
        return

    # Get owner and manager for this boutique
    owner_user = frappe.get_value("Boutique Owner", frappe.get_value("Boutique Details", doc.boutique, "owner"), "user")
    manager_user = frappe.get_value("Boutique Details", doc.boutique, "manager")

    # Remove previous permissions
    frappe.db.delete("User Permission", {"allow": "Customer", "for_value": doc.name})

    # Create permission for both users
    for user in filter(None, [owner_user, manager_user]):
        frappe.get_doc({
            "doctype": "User Permission",
            "user": user,
            "allow": "Customer",
            "for_value": doc.name,
            "apply_to_all_doctypes": 0,
            "applicable_for": "Customer"
        }).insert(ignore_permissions=True, ignore_links=True)
