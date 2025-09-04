frappe.ui.form.on("Boutique  Manager", {
    validate: function (frm) {
        const email = frm.doc.email;
        const phone = frm.doc.phone_number;
        if (email && !frappe.utils.validate_type(email, "email")) {
            frappe.throw(__('Please enter a valid email address.'));
        }
        const phoneRegex = /^[6-9]\d{9}$/;
        if (phone && !phoneRegex.test(phone)) {
            frappe.throw(__('Please enter a valid 10-digit phone number starting with 6–9.'));
        }
    }
});
