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
            items_text += item_line + "\n"

        # Compose message
        message = (
            f"🧵 *New Boutique Order Created!*\n"
            f"👤 Customer: {customer}\n"
            f"📦 Order #: {order_number}\n"
            f"🏢 Boutique: {boutique}\n"
            f"📅 Order Date: {order_date}\n"
            f"📦 Delivery Date: {delivery_date}\n\n"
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
