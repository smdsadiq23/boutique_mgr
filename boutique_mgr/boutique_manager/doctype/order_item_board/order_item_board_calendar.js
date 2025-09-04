frappe.views.calendar["Order Item Board"] = {
    field_map: {
        start: "delivery_date",
        end: "delivery_date",
        id: "name",
        title: "garment_type"
    },
    get_events_method: "boutique_mgr.boutique_manager.doctype.order_item_board.order_item_board.get_events",

    get_event_url: function(event) {
        console.log("Calendar Event Clicked:", event);
        if (event.boutique_order) {
            return "/app/boutique-order/" + event.boutique_order;
        }
        return "/app/order-item-board/" + event.name;
    }
};
