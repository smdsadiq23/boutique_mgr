frappe.ui.form.on('Boutique Order', {
  setup(frm) {
    frm.calculate_totals = function() {
      let total = 0;
      (frm.doc.order_items || []).forEach(item => total += item.total_amount || 0);
      frm.set_value('total_amount', total);

      let paid = 0;
      (frm.doc.payments || []).forEach(payment => paid += payment.amount || 0);
      frm.set_value('pending_amount', total - paid);
    };
  },

  order_items_add(frm) { frm.calculate_totals(); },
  order_items_remove(frm) { frm.calculate_totals(); },
  payments_add(frm) { frm.calculate_totals(); },
  payments_remove(frm) { frm.calculate_totals(); },

  validate(frm) {
    // Delivery date check
    if (frm.doc.order_date && frm.doc.delivery_date) {
      const orderDate = frappe.datetime.str_to_obj(frm.doc.order_date);
      const deliveryDate = frappe.datetime.str_to_obj(frm.doc.delivery_date);
      if (deliveryDate <= orderDate) {
        frappe.msgprint("Delivery Date must be after Order Date.");
        frappe.validated = false;
        return false;
      }
    }

    // Payments vs total amount check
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
  }
});

frappe.ui.form.on('Order Item', {
  quantity(frm, cdt, cdn) {
    calc_item_amount(frm, cdt, cdn);
  },

  price_per_quantity(frm, cdt, cdn) {
    calc_item_amount(frm, cdt, cdn);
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
            frm.dirty();
            frm.refresh_field('order_items');
          }
        }
      });
    }
  },

  form_render(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    let dialog = frm.fields_dict.order_items.grid.open_grid_row;
    if (!dialog) return;
    let wrapper = dialog.fields_dict.measurements.wrapper;
    $(wrapper).empty();

    let measurements = [];
    try {
      measurements = row.measurements_data ? JSON.parse(row.measurements_data) : [];
    } catch (e) { measurements = []; }

    // Dropdown state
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
      $(wrapper).on('input', '.measurement-value-input', function() {
        let idx = parseInt($(this).attr('data-idx'));
        measurements[idx].value = $(this).val();
        saveMeasurements();
      });

      $(wrapper).on('click', '.remove-measurement', function() {
        let idx = parseInt($(this).attr('data-idx'));
        measurements.splice(idx, 1);
        saveMeasurements();
        renderTable();
        attachHandlers();
      });

      $(wrapper).on('change', '#prev-order-select', function() {
        selectedOrder = $(this).val();
        $('#copy-prev-measurements', wrapper).prop('disabled', !selectedOrder);
      });

      $(wrapper).on('click', '#copy-prev-measurements', function() {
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
          callback: function(r) {
            if (r.message && r.message !== "[]") {
              try {
                measurements = JSON.parse(r.message);
                saveMeasurements();
                renderTable();
                attachHandlers();
                frappe.show_alert({message:"Copied from selected previous order!", indicator:'green'});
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
      frm.dirty();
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
        callback: function(r) {
          previousOrders = Array.isArray(r.message) ? r.message : [];
          renderTable();
          attachHandlers();
        }
      });
    }

    loadPreviousOrders();
  }
});

function calc_item_amount(frm, cdt, cdn) {
  const row = locals[cdt][cdn];
  row.total_amount = (row.quantity || 0) * (row.price_per_quantity || 0);
  frappe.model.set_value(cdt, cdn, 'total_amount', row.total_amount);
  frm.calculate_totals();
}
