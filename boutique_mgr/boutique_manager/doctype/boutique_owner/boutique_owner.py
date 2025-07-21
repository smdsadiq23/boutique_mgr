import frappe
import http.client
import ssl
from frappe.model.document import Document

class BoutiqueOwner(Document):
    def after_insert(self):
        frappe.logger().debug("Triggering WhatsApp")

        # UltraMsg credentials
        instance_id = "instance133490"  # Replace with your instance ID
        token = "g8c2i3kjavku27go"      # Replace with your UltraMsg token

        # Admin details
        admin_number = "+919840690368"  # Replace with actual admin number
        name = self.owner_name
        phone = self.phone

        # Message to admin
        message = f"🆕 New Boutique Owner Registered\nName: {name}\nPhone: {phone}"

        # Prepare payload
        payload = f"token={token}&to={admin_number}&body={message}"
        payload = payload.encode('utf8').decode('iso-8859-1')
        headers = {'content-type': "application/x-www-form-urlencoded"}

        try:
            conn = http.client.HTTPSConnection("api.ultramsg.com", context=ssl._create_unverified_context())
            url_path = f"/{instance_id}/messages/chat"
            conn.request("POST", url_path, payload, headers)
            res = conn.getresponse()
            data = res.read()
            frappe.logger().debug(f"WhatsApp to admin response: {data.decode('utf-8')}")
        except Exception as e:
            frappe.log_error(f"WhatsApp to admin failed: {str(e)}", "BoutiqueOwner WhatsApp Error")
