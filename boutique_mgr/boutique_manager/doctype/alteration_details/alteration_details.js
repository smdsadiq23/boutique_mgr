frappe.ui.form.on("Alteration Details", {
    onload(frm) {
        if (frm.is_new()) {
            frm.set_value("sent_date", frappe.datetime.get_today());
        }
    },
    refresh(frm) {
        frm.fields_dict["garment_details"].grid.get_field("garment_type").get_query = function(doc, cdt, cdn) {
            const bo = doc.boutique_order;
            if (!bo) {
                frappe.msgprint("Please select a Boutique Order first");
                return { query: "", filters: {} };
            }
            return {
                query: "boutique_mgr.boutique_manager.doctype.alteration_details.alteration_details.get_garments_for_order",
                filters: { boutique_order: bo }
            };
        };

        frm.fields_dict["garment_details"].grid.update_docfield_property("garment_type", "only_select", 1);
        frm.fields_dict["garment_details"].grid.update_docfield_property("garment_type", "ignore_link_creation", 1);

        hide_unwanted_columns(frm);
        update_grand_total(frm);

          frm.set_query("vendor", function() {
            if (!frm.doc.boutique) {
                frappe.msgprint("Please select a Boutique first");
                return { filters: {} };
            }
            return {
                filters: {
                    "boutique": frm.doc.boutique  
                }
            };
        });
    }
});


frappe.ui.form.on("Alteration Item", {
    garment_type(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (row.garment_type && frm.doc.boutique_order) {
            frappe.call({
                method: "boutique_mgr.boutique_manager.doctype.alteration_details.alteration_details.get_garment_quantity",
                args: {
                    boutique_order: frm.doc.boutique_order,
                    garment_type: row.garment_type
                },
                callback(r) {
                    if (r.message) {
                        frappe.model.set_value(cdt, cdn, "quantity", r.message);
                        if (row.price_per_quantity) {
                            frappe.model.set_value(cdt, cdn, "total_amount", r.message * row.price_per_quantity);
                        }
                        update_grand_total(frm);
                    }
                }
            });
        }
    },

    price_per_quantity(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (row.quantity && row.price_per_quantity) {
            frappe.model.set_value(cdt, cdn, "total_amount", row.quantity * row.price_per_quantity);
            update_grand_total(frm);
        }
    },

    quantity(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (row.quantity && row.price_per_quantity) {
            frappe.model.set_value(cdt, cdn, "total_amount", row.quantity * row.price_per_quantity);
            update_grand_total(frm);
        }
    }
});

function hide_unwanted_columns(frm) {
    let grid = frm.fields_dict["alteration_item"].grid;

    ["delivery_date", "status"].forEach(field => {
        grid.update_docfield_property(field, "reqd", 0);
        grid.update_docfield_property(field, "hidden", 1);
        grid.set_column_disp(field, false);
    });

    grid.refresh();
}

function update_grand_total(frm) {
    let total = 0;
    (frm.doc.garment_details || []).forEach(row => {
        if (row.total_amount) {
            total += row.total_amount;
        }
    });

    frm.set_value("grand_total", total || 0);

    (frm.doc.garment_details || []).forEach(row => {
        const grid_row = frm.fields_dict.garment_details.grid.get_row(row.name);
        if (grid_row) {
            const formatted = frappe.format(row.total_amount, { fieldtype: "Currency" });
            $(grid_row.fields_dict.total_amount.input).val(formatted);
        }
    });
}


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

frappe.ui.form.on('Alteration Details', {
  onload(frm) {
    if (frm.is_new() && !frm.doc.boutique) {
      handle_boutique_visibility(frm);
    }
  },
  refresh(frm) {
    handle_boutique_visibility(frm);
  }
});
