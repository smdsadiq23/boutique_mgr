frappe.ui.form.on('Boutique Details', {
  onload(frm) {
    if (frm.is_new() && frappe.user_roles.includes('Boutique Owner')) {
      frappe.call({
        method: "frappe.client.get",
        args: {
          doctype: "User",
          name: frappe.session.user
        },
        callback: function (user_res) {
          const current_email = user_res.message.email;
    
          frappe.call({
            method: "frappe.client.get_list",
            args: {
              doctype: "Boutique Owner",
              filters: { email: current_email },
              fields: ["name", "owner_name"]
            },
            callback: function (r) {
              if (r.message && r.message.length === 1) {
                frm.set_value('owner_name', r.message[0].name);
                frm.set_df_property('owner_name', 'read_only', 1);
                frm.set_df_property('owner_name', 'hidden', 1);
 
                frm.dashboard.add_comment(
                  `Creating boutique for: <strong>${r.message[0].owner_name}</strong>`,
                  'blue', true
                );
              } else {
                frappe.msgprint("No Boutique Owner record found for your user. Contact administrator.");
                frm.set_df_property('owner_name', 'read_only', 0);
                frm.set_df_property('owner_name', 'hidden', 0);
              }
            }
          });
        }
      });
    } else if (frm.is_new()) {
     
      frm.set_df_property('owner_name', 'read_only', 0);
      frm.set_df_property('owner_name', 'hidden', 0);
    }

    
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
