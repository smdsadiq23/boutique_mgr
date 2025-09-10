// Copyright (c) 2025, Sada and contributors
// For license information, please see license.txt

// frappe.ui.form.on("Boutique Vendor", {
// 	refresh(frm) {

// 	},
// });


function handle_boutique_visibility(frm) {
  frappe.call({
    method: "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order.get_user_boutique_info",
    callback: function (r) {
      if (!r.message) return;

      const info = r.message;
      frm.dashboard.clear_comment();

      if (info.role === "Boutique Manager") {
        handle_manager_boutique(frm, info);
      } else if (info.role === "Boutique Owner") {
        handle_owner_boutique(frm, info);
      } else {
        frm.set_df_property('boutique', 'hidden', 0);
        frm.set_df_property('boutique', 'read_only', 0);
      }
    }
  });
}

function handle_manager_boutique(frm, info) {
  if (info.auto_assign && info.boutique_id) {
    frm.set_value("boutique", info.boutique_id);
    frm.set_df_property("boutique", "hidden", 1);
    frm.set_df_property("boutique", "read_only", 1);
  } else {
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 1);
  }
}

function handle_owner_boutique(frm, info) {
  if (info.auto_assign && info.boutique_id) {
    frm.set_value("boutique", info.boutique_id);
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 1);
  } else if (info.boutiques && info.boutiques.length > 1) {
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 0);
    frm.set_query("boutique", () => ({
      filters: [
        ["Boutique Details", "name", "in", info.boutiques.map(b => b.name)]
      ]
    }));
  } else {
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 1);
  }
}

frappe.ui.form.on('Boutique Vendor', {
  onload(frm) {
    if (frm.is_new() && !frm.doc.boutique) {
      handle_boutique_visibility(frm);
    }
  },
  refresh(frm) {
    handle_boutique_visibility(frm);
  }
});
