frappe.ui.form.on('Boutique Owner', {
    // When email is entered, fetch user details if a User with this email exists
    email: function (frm) {
        const email = frm.doc.email;
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

        // Only check if the email is valid
        if (email && emailRegex.test(email)) {
            frappe.db.get_value('User', { email: email }, ['first_name', 'phone'])
                .then(r => {
                    if (r && r.message && Object.keys(r.message).length) {
                        // Populate if user exists
                        frm.set_value('owner_name', r.message.first_name || '');
                        frm.set_value('phone', r.message.phone || '');
                    }
                    // If no user found, do nothing (don't clear)
                })
                .catch(() => {
                    // Do nothing if error occurs
                });
        }
        // ❌ No "else" → fields won't be cleared anymore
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
