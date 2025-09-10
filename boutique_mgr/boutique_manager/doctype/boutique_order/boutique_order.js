function handle_boutique_visibility(frm) {
  // Use new server method for better performance
  frappe.call({
    method: "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order.get_user_boutique_info",
    callback: function (r) {
      if (!r.message) return;
      
      const info = r.message;
      
      // Clear previous dashboard comments
      frm.dashboard.clear_comment();
      
      if (info.role === "Boutique Manager") {
        handle_manager_boutique(frm, info);
      } else if (info.role === "Boutique Owner") {
        handle_owner_boutique(frm, info);
      } else {
        // Admin/System Manager - full access
        frm.set_df_property('boutique', 'hidden', 0);
        frm.set_df_property('boutique', 'read_only', 0);
        if (info.message) {
          frm.dashboard.add_comment(info.message, 'green', true);
        }
      }
    }
  });
}

function handle_manager_boutique(frm, info) {
  if (info.auto_assign && info.boutique_id) {
    // Auto-assign boutique and hide field
    frm.set_value("boutique", info.boutique_id);
    frm.set_df_property("boutique", "hidden", 1);
    frm.set_df_property("boutique", "read_only", 1);
    
    // Show success message
    frm.dashboard.add_comment(
      `🏢 ${info.message}`,
      'blue', true
    );
  } else {
    // Show error message
    frappe.msgprint({
      title: "Boutique Assignment Issue",
      message: info.message,
      indicator: "red"
    });
    
    // Make field visible but readonly
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 1);
  }
}

function handle_owner_boutique(frm, info) {
  if (info.auto_assign && info.boutique_id) {
    // Owner with single boutique - auto-assign but keep visible
    frm.set_value("boutique", info.boutique_id);
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 1);
    
    frm.dashboard.add_comment(
      `🏢 ${info.message}`,
      'green', true
    );
  } else if (info.boutiques && info.boutiques.length > 1) {
    // Owner with multiple boutiques - show dropdown
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 0);
    
    // Set custom query to show only owner's boutiques
    frm.set_query("boutique", function() {
      return {
        filters: [
          ["Boutique Details", "name", "in", info.boutiques.map(b => b.name)]
        ]
      };
    });

    frm.dashboard.add_comment(
      `🏪 ${info.message}`,
      'blue', true
    );
  } else {
    // No boutiques found
    frappe.msgprint({
      title: "No Boutiques Available",
      message: info.message,
      indicator: "orange"
    });
    
    frm.set_df_property("boutique", "hidden", 0);
    frm.set_df_property("boutique", "read_only", 1);
  }
}

function validate_boutique_permission(frm) {
  // Client-side validation to ensure user can access selected boutique
  return new Promise((resolve) => {
    frappe.call({
      method: "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order.validate_user_boutique_access",
      args: {
        boutique_id: frm.doc.boutique
      },
      callback: function (r) {
        if (r.message && r.message.valid) {
          resolve(true);
        } else {
          frappe.msgprint({
            title: "Access Denied",
            message: r.message ? r.message.message : "You don't have permission to create orders for this boutique.",
            indicator: "red"
          });
          frappe.validated = false;
          resolve(false);
        }
      }
    });
  });
}



// -- Show image preview in grid
function show_image_previews(frm) {
  const grid = frm.fields_dict.order_items && frm.fields_dict.order_items.grid;
  if (!grid) return;

  (frm.doc.order_items || []).forEach((item, idx) => {
    const $row = $(grid.wrapper)
      .find(`.grid-row[data-idx="${idx + 1}"] .col[data-fieldname="design_image"]`);
    $row.find('.image-thumb').remove();
    if (item?.design_image) {
      let image_url = item.design_image;
      if (!/^https?:\/\//.test(image_url) && !image_url.startsWith('/files/')) {
        image_url = '/files/' + image_url;
      }
      $row.append(`
        <a href="${image_url}" target="_blank" class="image-thumb" title="View Image">
          <img src="${image_url}" style="max-width:40px;max-height:40px;vertical-align:middle;margin-left:6px;border-radius:4px;border:1px solid #eee;">
        </a>
      `);
    }
  });
}

// --- Show image preview inside child row dialog
function show_dialog_image_preview(dialog, design_image) {
  $(dialog.wrapper).find('.image-thumb-dialog').remove();
  if (design_image) {
    let image_url = design_image;
    if (!/^https?:\/\//.test(image_url) && !image_url.startsWith('/files/')) {
      image_url = '/files/' + image_url;
    }
    let design_image_field = $(dialog.fields_dict.design_image.input_area || dialog.fields_dict.design_image.wrapper);
    if (design_image_field.length) {
      design_image_field.after(`
        <div class="image-thumb-dialog" style="margin:6px 0 12px 0">
          <a href="${image_url}" target="_blank" title="View Full Image">
            <img src="${image_url}" style="max-width:180px;max-height:180px;border-radius:6px;border:1.5px solid #d5d5d5;box-shadow:0 2px 8px #eee;">
          </a>
        </div>
      `);
    }
  }
}

frappe.ui.form.on('Boutique Order', {
  setup(frm) {
    frm.calculate_totals = function () {
      let total = 0;
      (frm.doc.order_items || []).forEach(item => {
        item.total_amount = (item.quantity || 0) * (item.price_per_quantity || 0);
        total += item.total_amount || 0;
    });
     
  //  get discount string
  let discount_str = (frm.doc.discount || "").toString().trim();
  let discount_value = 0;

  if (discount_str.endsWith("%")) {
    // % discount
    let percent = parseFloat(discount_str.slice(0, -1));
    if (!isNaN(percent)) {
      discount_value = (total * percent) / 100;
    }
  } else {
    // fixed amount discount
    let fixed = parseFloat(discount_str);
    if (!isNaN(fixed)) {
      discount_value = fixed;
    }
  }
      //NEW: calculate grand total after discount
     let grand_total = total - discount_value;
  if (grand_total < 0) grand_total = 0;

  frm.set_value('total_amount', grand_total);
      
      let paid = 0;
      (frm.doc.payments || []).forEach(payment => paid += payment.amount || 0);
      frm.set_value('pending_amount', grand_total - paid);

    };
  },

  onload(frm) {
    if (frm.is_new() && !frm.doc.boutique) {
      handle_boutique_visibility(frm);
    }
  },

   customer(frm) {
    if (!frm.doc.customer) {
      frm.set_value("boutique", null);
      return;
    }

    frappe.db.get_value("Customer", frm.doc.customer, "boutique", function(r) {
      let boutiques = [];
      if (r && r.boutique) {
        boutiques.push(r.boutique);
      }

      frappe.call({
        method: "frappe.client.get_list",
        args: {
          doctype: "Boutique Order",
          filters: { customer: frm.doc.customer },
          fields: ["boutique"],
          distinct: true
        },
        callback: function(res) {
          if (res.message) {
            res.message.forEach(row => {
              if (row.boutique && !boutiques.includes(row.boutique)) {
                boutiques.push(row.boutique);
              }
            });
          }

          frm.set_query("boutique", function() {
            if (boutiques.length) {
              return {
                filters: [
                  ["name", "in", boutiques]
                ]
              };
            } else {
              return {}; 
            }
          });

          if (r && r.boutique) {
            frm.set_value("boutique", r.boutique);
          }
        }
      });
    });
  },

  refresh(frm) {
    handle_boutique_visibility(frm);
    setTimeout(() => show_image_previews(frm), 180);
  },

  order_items_add(frm) { frm.calculate_totals(); setTimeout(() => show_image_previews(frm), 180); },
  order_items_remove(frm) { frm.calculate_totals(); setTimeout(() => show_image_previews(frm), 180); },
  payments_add(frm) { frm.calculate_totals(); },
  payments_remove(frm) { frm.calculate_totals(); },
  //ADDED: recalculate totals if discount field changes
  discount(frm) {
    frm.calculate_totals();
  },

  validate(frm) {
    // Skip validation if image is being updated
    if (frm._design_image_updating) {
      return true;
    }
    
    // Date validation
    if (frm.doc.order_date && frm.doc.delivery_date) {
      const orderDate = frappe.datetime.str_to_obj(frm.doc.order_date);
      const deliveryDate = frappe.datetime.str_to_obj(frm.doc.delivery_date);
      if (deliveryDate <= orderDate) {
        frappe.msgprint("Delivery Date must be after Order Date.");
        frappe.validated = false;
        return false;
      }
    }
    
    // Payment validation
    let total = frm.doc.total_amount || 0;
    let paid = 0;
    (frm.doc.payments || []).forEach(payment => paid += payment.amount || 0);
    if (paid > total) {
      frappe.msgprint("Total payments cannot exceed Total Amount.");
      frappe.validated = false;
      return false;
    }
    if ((total - paid) < 0) {
      frappe.msgprint("Pending amount cannot be negative.");
      frappe.validated = false;
      return false;
    }
    
    // Boutique validation - Critical for role-based access
    if (!frm.doc.boutique) {
      frappe.msgprint({
        title: "Boutique Required",
        message: "Please select a boutique before saving the order.",
        indicator: "red"
      });
      frappe.validated = false;
      return false;
    }

    // Additional validation: Check if user has permission for selected boutique
    return validate_boutique_permission(frm);
  },

  before_save(frm) {
    // Skip save if image is being updated
    if (frm._design_image_updating) {
      frappe.msgprint({
        title: "Processing Image",
        message: "Please wait while the image is being processed...",
        indicator: "blue"
      });
      return false;
    }
    
    // Ensure boutique is set based on user role before saving
    if (!frm.doc.boutique) {
      handle_boutique_visibility(frm);
      frappe.msgprint("Please wait while we assign your boutique...");
      return false;
    }
  }
});

function calc_item_amount(frm, cdt, cdn) {
  const row = locals[cdt][cdn];
  row.total_amount = (row.quantity || 0) * (row.price_per_quantity || 0);
  frappe.model.set_value(cdt, cdn, 'total_amount', row.total_amount);
  frm.calculate_totals && frm.calculate_totals();
}

frappe.ui.form.on('Order Item', {
  quantity(frm, cdt, cdn) {
    calc_item_amount(frm, cdt, cdn);
  },

  price_per_quantity(frm, cdt, cdn) {
    calc_item_amount(frm, cdt, cdn);
  },

  design_image(frm, cdt, cdn) {
    // Prevent auto-save when image is attached
    frm._design_image_updating = true;
    
    // Show processing indicator
    frappe.show_alert({
      message: "Processing design image...",
      indicator: "blue"
    });
    
    setTimeout(() => {
      try {
        show_image_previews(frm);
        let grid = frm.fields_dict.order_items.grid;
        let dialog = grid && grid.open_grid_row;
        if (dialog && dialog.doc && dialog.doc.name === locals[cdt][cdn].name) {
          show_dialog_image_preview(dialog, locals[cdt][cdn].design_image);
        }
      } catch (error) {
        console.log("Error in design image processing:", error);
      }
      
      // Reset flag after processing with additional delay
      setTimeout(() => {
        frm._design_image_updating = false;
        frappe.show_alert({
          message: "Design image ready!",
          indicator: "green"
        });
      }, 100);
    }, 200);
  },

  garment_type(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    if (row.garment_type) {
      frappe.call({
        method: 'frappe.client.get',
        args: {
          doctype: 'Garment Type',
          name: row.garment_type
        },
        callback(r) {
          if (r.message) {
            let defaults = (r.message.default_measurements || []).map(d => ({
              parameter_name: d.parameter_name,
              value: d.default_value || ''
            }));
            row.measurements_data = JSON.stringify(defaults);
            // Only mark dirty and refresh if not updating design image
            if (!frm._design_image_updating) {
              frm.dirty();
              frm.refresh_field('order_items');
            }
          }
        }
      });
    }
  },

  form_render(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    let dialog = frm.fields_dict.order_items.grid.open_grid_row;

    if (dialog) {
      show_dialog_image_preview(dialog, row.design_image);
    }

    let wrapper = dialog.fields_dict.measurements.wrapper;
    $(wrapper).empty();

    let measurements = [];
    try {
      measurements = row.measurements_data ? JSON.parse(row.measurements_data) : [];
    } catch (e) { measurements = []; }

    let previousOrders = [];
    let selectedOrder = "";

    function renderTable() {
      let dropdownHtml = `<select class="form-control" id="prev-order-select" style="width:65%;display:inline-block;margin-right:8px;">
        <option value="">Select Previous Order</option>
        ${previousOrders.map(o =>
        `<option value="${o.order_name}">${frappe.utils.escape_html(o.display)}</option>`
      ).join('')}
      </select>
      <button type="button" class="btn btn-xs btn-secondary" id="copy-prev-measurements" ${selectedOrder ? "" : "disabled"}>
        Copy
      </button>`;

      let html = `
        <div style="margin-bottom:10px;">
          ${dropdownHtml}
        </div>
        <table class="table table-bordered">
          <thead>
            <tr>
              <th>Parameter Name</th>
              <th>Value</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            ${measurements.map((m, idx) => `
              <tr data-idx="${idx}">
                <td>${frappe.utils.escape_html(m.parameter_name || '')}</td>
                <td>
                  <input type="text" class="form-control measurement-value-input" data-idx="${idx}" value="${frappe.utils.escape_html(m.value || '')}" />
                </td>
                <td>
                  <button type="button" class="btn btn-xs btn-danger remove-measurement" data-idx="${idx}">Remove</button>
                </td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      `;
      $(wrapper).html(html);
    }

    function attachHandlers() {
      $(wrapper).on('input', '.measurement-value-input', function () {
        let idx = parseInt($(this).attr('data-idx'));
        measurements[idx].value = $(this).val();
        saveMeasurements();
      });

      $(wrapper).on('click', '.remove-measurement', function () {
        let idx = parseInt($(this).attr('data-idx'));
        measurements.splice(idx, 1);
        saveMeasurements();
        renderTable();
        attachHandlers();
      });

      $(wrapper).on('change', '#prev-order-select', function () {
        selectedOrder = $(this).val();
        $('#copy-prev-measurements', wrapper).prop('disabled', !selectedOrder);
      });

      $(wrapper).on('click', '#copy-prev-measurements', function () {
        if (!selectedOrder) return;
        const customer = frm.doc.customer;
        const row_garment_type = row.garment_type;
        if (!customer || !row_garment_type) {
          frappe.msgprint("Customer and Garment Type are required.");
          return;
        }
        frappe.call({
          method: "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order.get_measurements_from_order",
          args: {
            customer: customer,
            garment_type: row_garment_type,
            order_name: selectedOrder
          },
          callback: function (r) {
            if (r.message && r.message !== "[]") {
              try {
                measurements = JSON.parse(r.message);
                saveMeasurements();
                renderTable();
                attachHandlers();
                frappe.show_alert({ message: "Copied from selected previous order!", indicator: 'green' });
              } catch (e) {
                frappe.msgprint("Failed to parse measurements from selected order.");
              }
            } else {
              frappe.msgprint("No measurements found in the selected order.");
            }
          }
        });
      });
    }

    function saveMeasurements() {
      row.measurements_data = JSON.stringify(measurements);
      // Only mark dirty if not updating design image
      if (!frm._design_image_updating) {
        frm.dirty();
      }
    }

    function loadPreviousOrders() {
      const customer = frm.doc.customer;
      const row_garment_type = row.garment_type;
      if (!customer || !row_garment_type) {
        renderTable();
        attachHandlers();
        return;
      }
      frappe.call({
        method: "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order.get_previous_orders_with_measurements",
        args: {
          customer: customer,
          garment_type: row_garment_type
        },
        callback: function (r) {
          previousOrders = Array.isArray(r.message) ? r.message : [];
          renderTable();
          attachHandlers();
        }
      });
    }

    loadPreviousOrders();
  }
});
