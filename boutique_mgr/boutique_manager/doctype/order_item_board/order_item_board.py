import frappe
from frappe.model.document import Document

class OrderItemBoard(Document):
    def validate(self):
        self.title = "" if not self.title else self.title.strip()

@frappe.whitelist()
def get_events(start, end, filters=None):
    """
    Calendar Events for Order Item Board but clickable as Boutique Order.
    """
    rows = frappe.db.get_all(
        "Order Item Board",
        fields=["name", "delivery_date", "garment_type", "boutique_order"],
        filters={"delivery_date": ["between", [start, end]]}
    )

    events = []
    for r in rows:
        if not r.boutique_order:
            continue

        events.append({
            "name": r.boutique_order,         
            "doctype": "Boutique Order",       
            "title": r.garment_type or "Order Item",
            "start": r.delivery_date,
            "end": r.delivery_date,
            "allDay": 1
        })

    return events


