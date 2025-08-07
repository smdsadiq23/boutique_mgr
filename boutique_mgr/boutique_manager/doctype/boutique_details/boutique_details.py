import frappe
from frappe.model.document import Document
from frappe.utils import cint  # ✅ Required to convert string to int safely

class BoutiqueDetails(Document):

    def before_insert(self):
        # Restrict boutique owner limit dynamically from boutique_limit field
        try:
            owner_doc = frappe.get_doc("Boutique Owner", self.owner_name)
        except frappe.DoesNotExistError:
            frappe.throw(f"Boutique Owner '{self.owner_name}' not found. Please select a valid Boutique Owner.")

        # Get boutique limit from the owner document
        boutique_limit = cint(owner_doc.boutique_limit or 0)

        # Count existing boutiques under the same owner
        existing_count = frappe.db.count("Boutique Details", {"owner_name": self.owner_name})

        # Check against the allowed limit
        if boutique_limit and existing_count >= boutique_limit:
            frappe.throw(f"Cannot create more boutiques. Limit of {boutique_limit} reached for this owner.")

    def after_insert(self):
        create_boutique_permissions(self)

    def on_update(self):
        create_boutique_permissions(self)




def create_boutique_permissions(doc):
    # --- OWNER ---
    owner_email = frappe.get_value("Boutique Owner", doc.owner_name, "email")
    owner_user = None
    if owner_email:
        owner_user = frappe.db.get_value("User", {"email": owner_email}, "name")

    # --- MANAGER ---
    manager_email = frappe.get_value("Boutique  Manager", doc.manager, "email")  # double space respected
    manager_user = None
    if manager_email:
        manager_user = frappe.db.get_value("User", {"email": manager_email}, "name")

    # Clear old permissions for this boutique
    frappe.db.delete("User Permission", {
        "allow": "Boutique Details",
        "for_value": doc.name
    })

    # Doctypes to assign
    doctypes = ["Boutique Details", "Customer", "Garment Type", "Boutique Order"]

    # Assign permissions to Owner
    if owner_user:
        for doctype in doctypes:
            frappe.get_doc({
                "doctype": "User Permission",
                "user": owner_user,
                "allow": "Boutique Details",
                "for_value": doc.name,
                "apply_to_all_doctypes": 0,
                "applicable_for": doctype
            }).insert(ignore_permissions=True, ignore_links=True)

    # Assign permissions to Manager
    if manager_user:
        for doctype in doctypes:
            frappe.get_doc({
                "doctype": "User Permission",
                "user": manager_user,
                "allow": "Boutique Details",
                "for_value": doc.name,
                "apply_to_all_doctypes": 0,
                "applicable_for": doctype
            }).insert(ignore_permissions=True, ignore_links=True)


@frappe.whitelist()
def get_boutique_managers(doctype, txt, searchfield, start, page_len, filters):
    """
    Custom query for Boutique Manager link field
    """
    return frappe.db.sql("""
        SELECT name, manager_name
        FROM `tabBoutique  Manager`
        WHERE manager_name LIKE %s
        LIMIT %s, %s
    """, ("%%%s%%" % txt, start, page_len))
