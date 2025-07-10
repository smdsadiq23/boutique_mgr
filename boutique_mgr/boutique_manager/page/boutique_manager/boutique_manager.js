frappe.pages['boutique-manager'].on_page_load = function(wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Boutique Manager',
		single_column: true
	});
}