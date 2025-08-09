import frappe
import http.client
import ssl
from frappe.model.document import Document

class BoutiqueOwner(Document):
    def after_insert(self):
        # Create User if not exists and email is provided
        if self.email and not frappe.db.exists("User", {"email": self.email}):
            # Ensure Boutique Owner role and profile exist
            ensure_boutique_owner_role_exists()
            
            user = frappe.get_doc({
                "doctype": "User",
                "email": self.email,
                "first_name": self.owner_name,
                "phone": self.phone,
                "send_welcome_email": 1,
                "role_profile_name": "Boutique Owner"  # Assign Role Profile
            })
            user.insert(ignore_permissions=True)
            
            # Assign Boutique Owner role directly as well
            user.add_roles("Boutique Owner")
            frappe.db.commit()

        # Send WhatsApp notification to admin
        frappe.logger().debug("Triggering WhatsApp")

        # UltraMsg credentials
        instance_id = "instance133490"  # Replace with your instance ID
        token = "g8c2i3kjavku27go"      # Replace with your UltraMsg token

        # Admin details
        admin_number = "+919840690368"  # Replace with actual admin number
        name = self.owner_name or "N/A"
        phone = self.phone or "N/A"

        # Message to admin
        message = f"🆕 New Boutique Owner Registered\nName: {name}\nPhone: {phone}"

        # Prepare payload
        payload = f"token={token}&to={admin_number}&body={message}".encode("utf-8")
        headers = {'content-type': "application/x-www-form-urlencoded"}

        try:
            conn = http.client.HTTPSConnection("api.ultramsg.com", context=ssl._create_unverified_context())
            url_path = f"/{instance_id}/messages/chat"
            conn.request("POST", url_path, payload, headers)
            res = conn.getresponse()
            data = res.read()
            frappe.logger().debug(f"WhatsApp to admin response: {data.decode('utf-8')}")
        except Exception as e:
            frappe.log_error(
                title="WhatsApp Notification Error",
                message=f"Failed to send WhatsApp notification: {str(e)}"
            )

def ensure_boutique_owner_role_exists():
    """Ensure Boutique Owner role exists in the system"""
    if not frappe.db.exists("Role", "Boutique Owner"):
        frappe.get_doc({
            "doctype": "Role",
            "role_name": "Boutique Owner",
            "description": "Role for Boutique Owners to manage their boutiques"
        }).insert(ignore_permissions=True)
        frappe.db.commit()
