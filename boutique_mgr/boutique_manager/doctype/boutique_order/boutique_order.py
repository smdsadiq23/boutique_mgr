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
