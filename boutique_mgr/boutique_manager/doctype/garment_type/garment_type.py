import frappe
from frappe.model.document import Document

class GarmentType(Document):
    pass
#     def after_insert(self):
#         create_garment_type_permissions(self)

#     def on_update(self):
#         create_garment_type_permissions(self)

# def create_garment_type_permissions(doc):
#     if not doc.boutique:
#         return

#     owner_user = frappe.get_value("Boutique Owner", frappe.get_value("Boutique Details", doc.boutique, "owner"), "user")
#     manager_user = frappe.get_value("Boutique Details", doc.boutique, "manager")

#     frappe.db.delete("User Permission", {"allow": "Garment Type", "for_value": doc.name})

#     for user in filter(None, [owner_user, manager_user]):
#         frappe.get_doc({
#             "doctype": "User Permission",
#             "user": user,
#             "allow": "Garment Type",
#             "for_value": doc.name,
#             "apply_to_all_doctypes": 0,
#             "applicable_for": "Garment Type"
#         }).insert(ignore_permissions=True, ignore_links=True)
