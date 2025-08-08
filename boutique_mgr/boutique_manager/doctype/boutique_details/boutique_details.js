frappe.ui.form.on('Boutique Details', {
  onload(frm) {
    // Auto-assign and hide owner_name for Boutique Owner login
    if (frappe.user_roles.includes('Boutique Owner')) {
      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Boutique Owner",
          filters: { email: frappe.session.user },
          fields: ["name"]
        },
        callback: function (r) {
          if (r.message && r.message.length === 1) {
            frm.set_value('owner_name', r.message[0].name);
            frm.set_df_property('owner_name', 'read_only', 1);
            frm.set_df_property('owner_name', 'hidden', 1);
          } else {
            frm.set_df_property('owner_name', 'read_only', 0);
            frm.set_df_property('owner_name', 'hidden', 0);
          }
        }
      });
    } else {
      frm.set_df_property('owner_name', 'read_only', 0);
      frm.set_df_property('owner_name', 'hidden', 0);
    }

    // Manager query (only one definition is enough)
    frm.set_query("manager", function () {
      if (frm.doc.owner_name) {
        return {
          query: "boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details.get_boutique_managers",
          filters: { owner_name: frm.doc.owner_name }
        };
      }
    });
  },

  owner_name(frm) {
    // Refresh manager query if owner changes
    frm.set_query("manager", function () {
      if (frm.doc.owner_name) {
        return {
          query: "boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details.get_boutique_managers",
          filters: { owner_name: frm.doc.owner_name }
        };
      }
    });
  }
});
