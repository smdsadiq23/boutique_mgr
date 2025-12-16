import frappe
from frappe import _

def _ensure_doc_obj(doc):
    """Accept either a document object or a name; return Document object."""
    if isinstance(doc, str):
        return frappe.get_doc("Boutique Order", doc)
    return doc

def sync_order_items(doc, method=None):
    """Compatibility shim: call the main implementation."""
    return sync_order_items_to_board(doc, method)

def sync_order_items_to_board(doc, method=None):
    """
    Sync Boutique Order -> Order Item Board
    Behaviour:
      - Removes existing board entries for this order
      - For each child row in order_items, create ONE board card
        (quantity stored in field, not as multiple rows)
    """
    doc = _ensure_doc_obj(doc)

    items = getattr(doc, "order_items", []) or []
    if not items:
        return

    frappe.db.delete("Order Item Board", {"boutique_order": doc.name})
    for row in items:
        qty = int(getattr(row, "quantity", 1) or 1)
        board_name = f"{doc.name}-{row.idx}"
        board_doc = frappe.get_doc({
            "doctype": "Order Item Board",
            "name": board_name,
            "boutique_order": doc.name,
            "order_item": getattr(row, "name", None),  
            "garment_type": getattr(row, "garment_type", None),
            "quantity": qty,                            
            "status": getattr(row, "status", "Draft"),
            "delivery_date": getattr(row, "delivery_date", None),
        })
        try:
            board_doc.insert(ignore_permissions=True)
        except frappe.DuplicateEntryError:
            frappe.db.set_value("Order Item Board", board_name, {
                "quantity": qty,
                "status": board_doc.status,
                "delivery_date": board_doc.delivery_date
            })

    frappe.db.commit()
    return True
def delete_order_items(doc, method=None):
    """Delete board entries when Boutique Order is deleted"""
    doc = _ensure_doc_obj(doc)
    frappe.db.delete("Order Item Board", {"boutique_order": doc.name})
    frappe.db.commit()
    return True

def update_child_from_kanban(doc, method=None):
    """
    When an Order Item Board card is updated (status changed via Kanban),
    reflect the change back to the original child row in Boutique Order if linked.
    """
    order_item_name = getattr(doc, "order_item", None)
    if order_item_name:
        try:
            frappe.db.set_value("Order Item", order_item_name, {
                "status": getattr(doc, "status", None),
                "delivery_date": getattr(doc, "delivery_date", None),
                "quantity": getattr(doc, "quantity", None)
            })
        except Exception:
            frappe.log_error(f"Failed to update child Order Item from board {doc.name}")
            raise
    else:
        parent = getattr(doc, "boutique_order", None)
        garment = getattr(doc, "garment_type", None)
        if parent and garment:
            child = frappe.db.get_value("Order Item", {"parent": parent, "garment_type": garment}, "name")
            if child:
                frappe.db.set_value("Order Item", child, {
                    "status": getattr(doc, "status", None),
                    "delivery_date": getattr(doc, "delivery_date", None),
                    "quantity": getattr(doc, "quantity", None)
                })
    return True
