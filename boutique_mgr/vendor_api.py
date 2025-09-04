import frappe

@frappe.whitelist()
def get_allowed_vendors(doctype, txt, searchfield, start, page_len, filters):
    """Return vendors linked to the selected boutique"""
    boutique = filters.get("boutique")
    if not boutique:
        return []

    # fetch vendors from Boutique Vendor doctype
    vendors = frappe.db.get_all(
        "Boutique Vendor",
        filters={"boutique": boutique},
        fields=["name", "vendor_name"],
        limit_page_length=20
    )

    # return in dropdown format [(value, label)]
    return [
        [v.name, v.vendor_name]
        for v in vendors
        if not txt or txt.lower() in v.vendor_name.lower()
    ]
