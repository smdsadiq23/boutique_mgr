frappe.ui.form.on('Customer', {
  onload(frm) {
    frappe.call({
      method: "frappe.client.get_value",
      args: {
        doctype: "Boutique Details",  // <-- updated DocType name
        filters: { "manager": frappe.session.user },
        fieldname: ["name"]
      },
      callback: function(r) {
        if (r.message) {
          // For Boutique Manager, auto-assign and hide
          frm.set_value('boutique', r.message.name);
          frm.set_df_property('boutique', 'hidden', 1);
        } else {
          // For Owner, see how many boutiques they have
          frappe.call({
            method: "frappe.client.get_list",
            args: {
              doctype: "Boutique Details",  // <-- updated DocType name
              filters: { "owner": frappe.session.user },
              fields: ["name"]
            },
            callback: function(resp) {
              if (resp.message && resp.message.length === 1) {
                frm.set_value('boutique', resp.message[0].name);
                frm.set_df_property('boutique', 'hidden', 1);
              } else if (resp.message && resp.message.length > 1) {
                frm.set_df_property('boutique', 'hidden', 0); // Show picker
              }
            }
          });
        }
      }
    });
  },

   validate: function (frm) {
        validate_phone(frm);
    }
});


// Helper function for phone validation
function validate_phone(frm) {
    const phone = frm.doc.phone_number;
    const phoneRegex = /^[6-9]\d{9}$/;

    if (phone && !phoneRegex.test(phone)) {
        frappe.msgprint(__('Please enter a valid 10-digit Indian phone number starting with 6-9'));
        frappe.validated = false;
    }
}