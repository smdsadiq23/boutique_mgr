app_name = "boutique_mgr"
app_title = "Boutique Mgr"
app_publisher = "Sada"
app_description = "Boutique"
app_email = "sadanand@cognitionx.tech"
app_license = "mit"
app_include_css = [
    "/assets/boutique_mgr/css/customStyle.css",
    "/assets/boutique_mgr/css/hide_kanban.css"
]
# web_include_css = "/assets/boutique_mgr/css/style.css"
app_include_js = [
    "/assets/boutique_mgr/js/theme_toggle.js",
    "/assets/boutique_mgr/js/kanban_override.js",
] 
   



# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "boutique_mgr",
# 		"logo": "/assets/boutique_mgr/logo.png",
# 		"title": "Boutique Mgr",
# 		"route": "/boutique_mgr",
# 		"has_permission": "boutique_mgr.api.permission.has_app_permission"
# 	}
# ]

#link css assetss

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/boutique_mgr/css/boutique_mgr.css"
# app_include_js = "/assets/boutique_mgr/js/boutique_mgr.js"

# include js, css files in header of web template
# web_include_css = "/assets/boutique_mgr/css/boutique_mgr.css"
# web_include_js = "/assets/boutique_mgr/js/boutique_mgr.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "boutique_mgr/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "boutique_mgr/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "boutique_mgr.utils.jinja_methods",
# 	"filters": "boutique_mgr.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "boutique_mgr.install.before_install"
after_install = "boutique_mgr.setup.install_roles.execute"

# Uninstallation
# ------------

# before_uninstall = "boutique_mgr.uninstall.before_uninstall"
# after_uninstall = "boutique_mgr.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "boutique_mgr.utils.before_app_install"
# after_app_install = "boutique_mgr.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "boutique_mgr.utils.before_app_uninstall"
# after_app_uninstall = "boutique_mgr.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "boutique_mgr.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"Boutique Details": "boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details.get_permission_query_conditions",
	"Customer": "boutique_mgr.boutique_manager.doctype.customer.customer_permissions.get_permission_query_conditions",
	"Boutique Order": "boutique_mgr.boutique_manager.doctype.boutique_order.boutique_order_permissions.get_permission_query_conditions",
	"Garment Type": "boutique_mgr.boutique_manager.doctype.garment_type.garment_type_permissions.get_permission_query_conditions",
    "Alteration Details": "boutique_mgr.boutique_manager.doctype.alteration_details.alteration_details_permissions.get_permission_query_conditions",
    "Order Item Board": "boutique_mgr.boutique_manager.doctype.order_item_board.order_item_board_permissions.get_permission_query_conditions",
    "Boutique Vendor": "boutique_mgr.boutique_manager.doctype.boutique_vendor.boutique_vendor_permissions.get_permission_query_conditions",
     }
#
has_permission = {
	"Boutique Details": "boutique_mgr.boutique_manager.doctype.boutique_details.boutique_details.has_permission",
}

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"boutique_mgr.tasks.all"
# 	],
# 	"daily": [
# 		"boutique_mgr.tasks.daily"
# 	],
# 	"hourly": [
# 		"boutique_mgr.tasks.hourly"
# 	],
# 	"weekly": [
# 		"boutique_mgr.tasks.weekly"
# 	],
# 	"monthly": [
# 		"boutique_mgr.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "boutique_mgr.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "boutique_mgr.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "boutique_mgr.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["boutique_mgr.utils.before_request"]
# after_request = ["boutique_mgr.utils.after_request"]

# Job Events
# ----------
# before_job = ["boutique_mgr.utils.before_job"]
# after_job = ["boutique_mgr.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"boutique_mgr.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

fixtures = ["Kanban Board", "Calendar View", "Report", "Workspace", "Dashboard Chart", "Dashboard", "Number Card"]
# Document Events
# ---------------
# if your api.py is at boutique_mgr/api.py:
doc_events = {
    "Boutique Order": {
        "after_insert": "boutique_mgr.api.sync_order_items",
        "on_update": "boutique_mgr.api.sync_order_items",
        "on_trash": "boutique_mgr.api.delete_order_items"
    },
    "Order Item Board": {
        "on_update": "boutique_mgr.api.update_child_from_kanban"
    }
}


