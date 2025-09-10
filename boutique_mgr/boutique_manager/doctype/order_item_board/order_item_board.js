frappe.views.calendar["Boutique Order"] = {
    field_map: {
        start: "delivery_date",
        end: "delivery_date",
        id: "name",
        title: "garment_type"   
    },
    get_events_method:
        "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order.get_calendar_events",
};
