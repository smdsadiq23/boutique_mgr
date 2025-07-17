import frappe
from frappe.model.document import Document

class BoutiqueDetails(Document):
    def before_insert(self):
        # Restrict boutique owner limit
        try:
            owner_doc = frappe.get_doc("Boutique Owner", self.owner_name)
        except frappe.DoesNotExistError:
            frappe.throw(f"Boutique Owner '{self.owner_name}' not found. Please select a valid Boutique Owner.")

        existing = frappe.db.count("Boutique Details", {"owner_name": self.owner_name})
        if existing >= int(getattr(owner_doc, "boutique_limit", 1)):
            frappe.throw("This owner cannot create more boutiques (limit reached).")
        
        # Restrict manager to one boutique
        if self.manager:
            count = frappe.db.count("Boutique Details", {"manager": self.manager})
            if count > 0:
                frappe.throw("This manager is already assigned to another boutique. Please select a different manager.")

    def validate(self):
        # Also enforce the manager uniqueness on update
        if self.manager:
            count = frappe.db.count("Boutique Details", {
                "manager": self.manager,
                "name": ["!=", self.name]
            })
            if count > 0:
                frappe.throw("This manager is already assigned to another boutique. Please select a different manager.")

    def after_insert(self):
        create_boutique_permissions(self)
        
    def on_update(self):
        create_boutique_permissions(self)

def create_boutique_permissions(doc):
    owner_user = frappe.get_value("Boutique Owner", doc.owner_name, "user")
    manager_user = getattr(doc, "manager", None)
    frappe.db.delete("User Permission", {"allow": "Boutique Details", "for_value": doc.name})
    for user in filter(None, [owner_user, manager_user]):
        for doctype in ["Boutique Details", "Customer", "Garment Type", "Boutique Order"]:
            frappe.get_doc({
                "doctype": "User Permission",
                "user": user,
                "allow": "Boutique Details",
                "for_value": doc.name,
                "apply_to_all_doctypes": 0,
                "applicable_for": doctype
            }).insert(ignore_permissions=True, ignore_links=True)
            
@frappe.whitelist()
def get_boutique_managers(doctype, txt, searchfield, start, page_len, filters):
    """
    Used for Link field queries in the 'manager' field of Boutique Details.
    Filters users who:
      - have the 'Boutique Manager' role
      - were created by the current owner (created_by_owner field)
    """
    import json
    if isinstance(filters, str):
        filters = json.loads(filters)
    owner_name = filters.get("owner_name")
    query = """
    SELECT u.name, u.full_name
    FROM `tabUser` u
    JOIN `tabHas Role` r ON r.parent = u.name
    WHERE r.role = 'Boutique Manager'
      AND (u.name LIKE %s OR u.full_name LIKE %s)
    ORDER BY u.full_name
    LIMIT %s, %s
"""
    return frappe.db.sql(query, (f"%{txt}%", f"%{txt}%", start, page_len))
