import frappe
from frappe.model.document import Document

class GarmentType(Document):
    def after_insert(self):
        create_garment_type_permissions(self)

    def on_update(self):
        create_garment_type_permissions(self)


def create_garment_type_permissions(doc):
    if not doc.boutique:
        return

    # Get owner's email and convert it to user
    owner_email = frappe.get_value(
        "Boutique Owner",
        frappe.get_value("Boutique Details", doc.boutique, "owner"),
        "email"
    )
    owner_user = frappe.db.get_value("User", {"email": owner_email}, "name")

    # Delete old permissions
    frappe.db.delete("User Permission", {"allow": "Garment Type", "for_value": doc.name})

    # Assign permissions only for owner
    if owner_user:
        frappe.get_doc({
            "doctype": "User Permission",
            "user": owner_user,
            "allow": "Garment Type",
            "for_value": doc.name,
            "apply_to_all_doctypes": 0,
            "applicable_for": "Garment Type"
        }).insert(ignore_permissions=True, ignore_links=True)
