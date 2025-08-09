frappe.ui.form.on('Customer', {
  onload(frm) {
    handle_boutique_visibility(frm);
  },

  refresh(frm) {
    handle_boutique_visibility(frm);
  },

  before_save(frm) {
    // Ensure boutique is set before saving, especially for quick entry
    if (frm.is_new() && !frm.doc.boutique) {
      return new Promise((resolve, reject) => {
        auto_assign_boutique(frm, resolve, reject);
      });
    }
  },

  validate: function (frm) {
    validate_phone(frm);
  }
});

// Auto-assign boutique for quick entry and before save
function auto_assign_boutique(frm, resolve, reject) {
    frappe.call({
        method: "boutique_mgr.boutique_manager.doctype.customer.customer.get_user_boutique_info",
        callback: function(r) {
            if (r.message) {
                const user_info = r.message;
                
                if (user_info.role === 'manager' && user_info.boutique) {
                    // Manager: auto-assign their boutique
                    frm.set_value('boutique', user_info.boutique);
                    resolve();
                } else if (user_info.role === 'owner' && user_info.boutique_count === 1 && user_info.boutique) {
                    // Owner with single boutique: auto-assign
                    frm.set_value('boutique', user_info.boutique);
                    resolve();
                } else if (user_info.role === 'owner' && user_info.boutique_count > 1) {
                    // Owner with multiple boutiques: show message and reject save
                    frappe.msgprint({
                        title: __('Boutique Selection Required'),
                        message: __('Please select which boutique this customer belongs to.'),
                        indicator: 'yellow'
                    });
                    reject();
                } else {
                    // No boutique found or access
                    frappe.msgprint({
                        title: __('No Boutique Access'),
                        message: __('You need to be assigned to a boutique to create customers.'),
                        indicator: 'red'
                    });
                    reject();
                }
            } else {
                reject();
            }
        },
        error: function() {
            reject();
        }
    });
}

// Handle boutique visibility based on user role
function handle_boutique_visibility(frm) {
    if (frm.is_new()) {
        frappe.call({
            method: "boutique_mgr.boutique_manager.doctype.customer.customer.get_user_boutique_info",
            callback: function(r) {
                if (r.message) {
                    const user_info = r.message;
                    
                    if (user_info.role === 'manager') {
                        handle_manager_boutique(frm, user_info);
                    } else if (user_info.role === 'owner') {
                        handle_owner_boutique(frm, user_info);
                    }
                }
            }
        });
    }
}

// Handle manager boutique (auto-assign and hide)
function handle_manager_boutique(frm, user_info) {
    if (user_info.boutique) {
        frm.set_value('boutique', user_info.boutique);
        frm.set_df_property('boutique', 'hidden', 1);
        frm.set_df_property('boutique', 'read_only', 1);
    }
}

// Handle owner boutique (show dropdown if multiple)
function handle_owner_boutique(frm, user_info) {
    if (user_info.boutique_count === 1) {
        frm.set_value('boutique', user_info.boutique);
        frm.set_df_property('boutique', 'hidden', 1);
        frm.set_df_property('boutique', 'read_only', 1);
    } else if (user_info.boutique_count > 1) {
        frm.set_df_property('boutique', 'hidden', 0);
        frm.set_df_property('boutique', 'reqd', 1);
        
        // Set filter to show only owner's boutiques
        frm.set_query('boutique', function() {
            return {
                filters: [
                    ['Boutique Details', 'owner_name', '=', user_info.owner_name]
                ]
            };
        });
    }
}

// Helper function for phone validation
function validate_phone(frm) {
    const phone = frm.doc.phone_number;
    const phoneRegex = /^[6-9]\d{9}$/;

    if (phone && !phoneRegex.test(phone)) {
        frappe.msgprint(__('Please enter a valid 10-digit Indian phone number starting with 6-9'));
        frappe.validated = false;
    }
}