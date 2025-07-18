frappe.ui.form.on('Garment Type', {
  onload(frm) {
    frappe.call({
      method: "frappe.client.get_value",
      args: {
        doctype: "Boutique Details",
        filters: { "manager": frappe.session.user },
        fieldname: ["name"]
      },
      callback: function(r) {
        if (r.message) {
          frm.set_value('boutique', r.message.name);
          frm.set_df_property('boutique', 'hidden', 1);
        } else {
          frappe.call({
            method: "frappe.client.get_list",
            args: {
              doctype: "Boutique Details",
              filters: { "owner": frappe.session.user },
              fields: ["name"]
            },
            callback: function(resp) {
              if (resp.message && resp.message.length === 1) {
                frm.set_value('boutique', resp.message[0].name);
                frm.set_df_property('boutique', 'hidden', 1);
              } else if (resp.message && resp.message.length > 1) {
                frm.set_df_property('boutique', 'hidden', 0);
              }
            }
          });
        }
      }
    });
  }
});
