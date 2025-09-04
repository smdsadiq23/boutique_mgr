frappe.ready(() => {
    frappe.after_ajax(() => {
        // Wait until calendar is rendered
        const interval = setInterval(() => {
            const $calendar = $('[data-view="Calendar"] .fc-event');
            if ($calendar.length) {
                clearInterval(interval);
                console.log("Calendar found. Attaching custom click handler...");

                $calendar.off("click").on("click", function (e) {
                    e.preventDefault();
                    const event = $(this).data("fcSeg")?.event;
                    const props = event?._def?.extendedProps;

                    if (props && props.boutique_order) {
                        frappe.set_route("Form", "Boutique Order", props.boutique_order);
                    } else {
                        console.warn("No boutique_order found in event:", event);
                    }
                });
            }
        }, 500);
    });
});
