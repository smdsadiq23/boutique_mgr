import frappe
from frappe.model.document import Document
from datetime import datetime

class AlterationDetails(Document):

    def autoname(self):
        """Generate sequential name like <boutique_order>-ALT-0001"""
        if not self.boutique_order:
            frappe.throw("Cannot generate name: boutique_order is empty")
        last_seq = frappe.db.sql(
            """
            SELECT MAX(CAST(SUBSTRING_INDEX(name, '-', -1) AS UNSIGNED))
            FROM `tabAlteration Details`
            WHERE boutique_order=%s
            """,
            (self.boutique_order,),
        )[0][0] or 0

        seq_number = str(last_seq + 1).zfill(4)
        self.name = f"{self.boutique_order}-ALT-{seq_number}"

    def setup_meta(self):
        """Hide system 'name' field in form."""
        if "name" in self.meta.fields_map:
            self.meta.fields_map["name"].hidden = 1
            self.meta.get_field("name").hidden = 1

    def validate(self):
        if not self.boutique_order:
            return
        
        bo_items = frappe.get_all(
            "Order Item",
            filters={"parent": self.boutique_order},
            fields=["garment_type", "delivery_date"]
        )
        delivery_map = {
            item.garment_type: frappe.utils.getdate(item.delivery_date)
            for item in bo_items if item.delivery_date
        }
        if not self.sent_date:
            self.sent_date = frappe.utils.nowdate()
        else:
            self.sent_date = frappe.utils.getdate(self.sent_date)

        if self.return_date and isinstance(self.return_date, str):
            self.return_date = frappe.utils.getdate(self.return_date)

        if self.return_date and self.sent_date:
            if self.return_date < self.sent_date:
                frappe.throw(
                    f"Return Date ({self.return_date}) must be after Sent Date ({self.sent_date})"
                )

        self.check_garment_allocation()


    def check_garment_allocation(self):
        for item in self.garment_details:
            if not item.garment_type:
                continue

            if not item.quantity or item.quantity == 0:
                frappe.throw(f"Quantity for '{item.garment_type}' cannot be 0")

            total_qty = frappe.db.get_value(
                "Order Item",
                {"parent": self.boutique_order, "garment_type": item.garment_type},
                "quantity",
            ) or 0

            used_qty = frappe.db.sql(
                """
                SELECT SUM(quantity)
                FROM `tabAlteration Item`
                WHERE parenttype='Alteration Details'
                  AND parent != %s
                  AND parentfield='garment_details'
                  AND garment_type=%s
                  AND parent IN (
                      SELECT name FROM `tabAlteration Details` WHERE boutique_order=%s
                  )
                """,
                (self.name or "", item.garment_type, self.boutique_order),
            )[0][0] or 0

            balance = total_qty - used_qty

            if item.quantity > balance:
                frappe.throw(
                    f"Cannot select {int(item.quantity)} of '{item.garment_type}'. "
                    f"Already used: {int(used_qty)}, Balance available: {int(balance)}"
                )

class AlterationItem(Document):
    def validate(self):
        if self.garment_type:
            self.garment_type = (
                str(self.garment_type)
                .replace("\u00A0", " ")
                .strip()
                .strip(",")
            )
            if not self.garment_type:
                self.garment_type = None

        if not self.quantity:
            self.quantity = 0

        if self.price_per_quantity:
            self.total_amount = self.quantity * self.price_per_quantity
        else:
            self.total_amount = 0

@frappe.whitelist()
def get_garments_for_order(doctype, txt, searchfield, start, page_len, filters):
    boutique_order = (filters or {}).get("boutique_order")
    if not boutique_order:
        return []

    rows = frappe.get_all(
        "Order Item",
        filters={"parent": boutique_order},
        fields=["garment_type"]
    )

    seen = set()
    out = []
    needle = (txt or "").strip().lower()

    for r in rows:
        raw = (r.get("garment_type") or "").replace("\u00A0", " ").strip()
        if not raw:
            continue
        parts = [p.strip().strip(",") for p in raw.split(",")]
        for p in parts:
            if not p:
                continue
            if needle and needle not in p.lower():
                continue
            if p not in seen:
                seen.add(p)
                out.append((p,))     

    return out[start: start + page_len]

@frappe.whitelist()
def get_garment_quantity(boutique_order, garment_type):
    gt = (garment_type or "").replace("\u00A0", " ").strip().strip(",")
    if not gt:
        return 0
    return (
        frappe.db.get_value(
            "Order Item",
            {"parent": boutique_order, "garment_type": gt},
            "quantity",
        )
        or 0
    )

