frappe.ui.form.on('Boutique Owner', {
    // When user is selected
    user: function (frm) {
        if (frm.doc.user) {
            frappe.db.get_doc('User', frm.doc.user).then(user => {
                frm.set_value('email', user.email);
                frm.set_value('owner_name', user.first_name);
            });
        }
    },

    // Trigger validation only on submit
    validate: function (frm) {
        validate_phone(frm);
    }
});

// Helper function for phone validation
function validate_phone(frm) {
    const phone = frm.doc.phone;
    const phoneRegex = /^[6-9]\d{9}$/;

    if (phone && !phoneRegex.test(phone)) {
        frappe.msgprint(__('Please enter a valid 10-digit Indian phone number starting with 6-9'));
        frappe.validated = false;
    }
}
