import frappe
from frappe.model.document import Document

class Customer(Document):
    def validate(self):
        self.validate_phone_number()  # Added phone validation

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
