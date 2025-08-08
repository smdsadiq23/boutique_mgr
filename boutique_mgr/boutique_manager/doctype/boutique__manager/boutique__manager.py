import frappe
from frappe.model.document import Document

class BoutiqueManager(Document):
    def after_insert(self):
        self.create_user_if_not_exists()

    def create_user_if_not_exists(self):
        # Check if a user with the same email already exists
        if frappe.db.exists("User", self.email):
            frappe.msgprint(f"User with email {self.email} already exists.")
            return

        # Create a new user
        user = frappe.get_doc({
            "doctype": "User",
            "email": self.email,
            "first_name": self.manager_name,
            "phone": self.phone_number,
            "send_welcome_email": 1,  # User will get an email to set password
            "enabled": 1
        })

        # Assign role profile (ensure the ID matches the Role Profile ID)
        user.role_profile_name = "Boutique Manager"

        # Insert user
        user.insert(ignore_permissions=True)

        # Add specific role as well (in case role profile is not applied)
        user.add_roles("Boutique Manager")

       # frappe.msgprint(f"User {self.email} created successfully and welcome email sent.")
