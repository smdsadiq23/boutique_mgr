import frappe, json
from frappe.model.document import Document
from frappe.utils import getdate

class BoutiqueOrder(Document):

    def validate(self):
        # Validate delivery date after order date
        if self.delivery_date and self.order_date and getdate(self.delivery_date) <= getdate(self.order_date):
            frappe.throw("Delivery Date must be after Order Date.")

        self.total_amount = sum(getattr(item, "total_amount", 0) for item in self.order_items)
        total_payments = sum(getattr(p, "amount", 0) for p in (self.payments or []))
        self.pending_amount = self.total_amount - total_payments

        if total_payments > self.total_amount:
            frappe.throw("Total payments cannot exceed Total Amount.")

        if self.pending_amount < 0:
            frappe.throw("Pending amount cannot be negative.")

    def before_save(self):
        for item in self.order_items:
            if not item.measurements_data:
                defaults = frappe.get_all(
                    'Measurement Parameter',
                    filters={'parent': item.garment_type},
                    fields=['parameter_name', 'default_value']
                )
                item.measurements_data = json.dumps(
                    [
                        {"parameter_name": p.parameter_name, "value": p.default_value or ""}
                        for p in defaults
                    ],
                    indent=2
                )

    def after_insert(self):
        self.send_whatsapp_to_admin()
        self.send_email_to_admin()

    def send_whatsapp_to_admin(self):
        import http.client
        import ssl

        instance_id = "instance133490"  # Replace with your UltraMsg instance ID
        token = "g8c2i3kjavku27go"      # Replace with your token
        admin_number = "+919840690368"  # Replace with actual admin number (add country code)

        # Basic order details
        customer_doc = frappe.get_doc("Customer", self.customer)
        customer = customer_doc.customer_name
        order_number = self.order_number
        boutique = self.boutique
        order_date = self.order_date
        delivery_date = self.delivery_date

        # Build order item lines
        items_text = ""
        for i, item in enumerate(self.order_items, start=1):
            item_line = f"{i}. {item.garment_type} x{item.quantity} @ ₹{item.price_per_quantity:,.2f}"
        #   items_text += item_line + "\n"
        items_text = ""
        for idx, item in enumerate(self.order_items, 1):
            item_text = f"{idx}. {item.garment_type} (Qty: {item.quantity}, ₹{item.total_amount:,.2f})"
            
            # Add measurements if available
            if item.measurements_data:
                try:
                    measurements = json.loads(item.measurements_data)
                    if measurements:
                        meas_lines = "\n   ".join(f"- {m['parameter_name']}: {m['value']}" for m in measurements if m.get("value"))
                        item_text += f"\n   📏 Measurements:\n   {meas_lines}"
                except Exception:
                    pass  # fail silently if data is malformed

            items_text += item_text + "\n"

        # Compose message
        message = (
            f"🧵 *New Boutique Order Created!*\n"
            f"👤 Customer: {customer}\n"
            f"📦 Order #: {order_number}\n"
            f"🏢 Boutique: {boutique}\n"
            f"📅 Order Date: {order_date}\n"
            f"📦 Delivery Date: {delivery_date}\n\n"
            f"💰 Total Amount: ₹{self.total_amount:,.2f}\n"
            f"🧾 Pending Amount: ₹{self.pending_amount:,.2f}\n\n"
            f"🧥 *Items Ordered:*\n{items_text}"
        )

        # WhatsApp API Payload
        payload = f"token={token}&to={admin_number}&body={message}"
        payload = payload.encode('utf8').decode('iso-8859-1')
        headers = {'content-type': "application/x-www-form-urlencoded"}

        try:
            conn = http.client.HTTPSConnection("api.ultramsg.com", context=ssl._create_unverified_context())
            conn.request("POST", f"/{instance_id}/messages/chat", payload, headers)
            res = conn.getresponse()
            data = res.read()
            frappe.logger().debug(f"WhatsApp message response: {data.decode('utf-8')}")
        except Exception as e:
            frappe.log_error(f"WhatsApp message failed: {str(e)}", "Boutique Order WhatsApp Error")

    def send_email_to_admin(self):
        admin_email = "vishnubalannellipura@gmail.com"
        subject = f"{self.boutique} - #{self.order_number}"

        items_html = ""
        for item in self.order_items:
            measurements_html = ""
            if item.measurements_data:
                try:
                    measurements = json.loads(item.measurements_data)
                    if measurements:
                        measurements_html = "<ul style='margin: 6px 0 0 14px;'>"
                        for m in measurements:
                            if m.get("value"):
                                measurements_html += f"<li>{frappe.utils.escape_html(m['parameter_name'])}: {frappe.utils.escape_html(m['value'])}</li>"
                        measurements_html += "</ul>"
                except Exception:
                    pass

            # Show design image if available
            image_html = ""
            if item.design_image:
                image_html = f"<br><img src='{item.design_image}' alt='Design Image' style='max-width:200px;margin-top:5px;border:1px solid #ccc;'>"

            items_html += f"<li><strong>{item.garment_type}</strong> (Qty: {item.quantity}, ₹{item.total_amount:,.2f}){measurements_html}{image_html}</li>"

        message = f"""
            <h3>New Order Created</h3>
            <p><strong>Customer:</strong> {self.customer}</p>
            <p><strong>Boutique:</strong> {self.boutique}</p>
            <p><strong>Order Date:</strong> {self.order_date}</p>
            <p><strong>Delivery Date:</strong> {self.delivery_date}</p>
            <p><strong>Total:</strong> ₹{self.total_amount:,.2f}</p>
            <p><strong>Pending Amount:</strong> ₹{self.pending_amount:,.2f}</p>
            <p><strong>Items:</strong></p>
            <ul>{items_html}</ul>
        """

        frappe.sendmail(
            recipients=[admin_email],
            subject=subject,
            message=message
        )

@frappe.whitelist()
def get_previous_orders_with_measurements(customer, garment_type):
    result = []
    orders = frappe.get_all(
        "Boutique Order",
        filters={"customer": customer},
        order_by="creation desc",
        limit=10
    )
    for order in orders:
        order_doc = frappe.get_doc("Boutique Order", order.name)
        for item in order_doc.order_items:
            if item.garment_type == garment_type and item.measurements_data:
                result.append({
                    "order_name": order.name,
                    "order_date": order_doc.order_date,
                    "display": f"{order_doc.order_date} - {order.name}"
                })
                break
    return result

@frappe.whitelist()
def get_measurements_from_order(customer, garment_type, order_name):
    order_doc = frappe.get_doc("Boutique Order", order_name)
    for item in order_doc.order_items:
        if item.garment_type == garment_type and item.measurements_data:
            return item.measurements_data
    return "[]"
