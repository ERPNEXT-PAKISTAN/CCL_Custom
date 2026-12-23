app_name = "ccl_custom"
app_title = "CCL Customizations"
app_publisher = "Cotton Craft Pvt Ltd"
app_description = "CCL Customizations for shared ERPNext custom features across companies."
app_email = "taimoor986@gmail.com"
app_license = "mit"
required_apps = ["erpnext"]

# Small company-specific behavior stays in this app instead of being patched into
# the Frappe and ERPNext source repositories.
app_include_js = ["/assets/ccl_custom/js/ccl_core_overrides.js"]

add_to_apps_screen = [
	{
		"name": "ccl_custom",
		"app_title": "CCL",
		"app_logo_url": "/assets/ccl_custom/images/ccl_logo.svg",
		"logo": "/assets/ccl_custom/images/ccl_logo.svg",
		"title": "CCL",
		"route": "/app/ccl-dashboard",
	}
]

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "ccl_custom",
# 		"logo": "/assets/ccl_custom/logo.png",
# 		"title": "CCL Customizations",
# 		"route": "/ccl_custom",
# 		"has_permission": "ccl_custom.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `ccl_custom/dock/ccl_custom/ccl_custom.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ccl_custom/css/ccl_custom.css"
# app_include_js = "/assets/ccl_custom/js/ccl_custom.js"

# include js, css files in header of web template
# web_include_css = "/assets/ccl_custom/css/ccl_custom.css"
# web_include_js = "/assets/ccl_custom/js/ccl_custom.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ccl_custom/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
	"Employee": "public/js/employee.js",
	"Master 2017-24": "public/js/master_2017_24.js",
	"Quotation": "public/js/quotation_competitor_rates.js",
	"Shift Type": "public/js/shift_type.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "ccl_custom/public/icons.svg"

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
# 	"methods": "ccl_custom.utils.jinja_methods",
# 	"filters": "ccl_custom.utils.jinja_filters"
# }

# Installation
# ------------

after_install = [
	"ccl_custom.setup.sales_price_access.setup_sales_price_access",
	"ccl_custom.setup.sales_invoice.setup_sales_invoice_territory",
]
after_migrate = [
	"ccl_custom.setup.sales_price_access.setup_sales_price_access",
	"ccl_custom.setup.sales_invoice.setup_sales_invoice_territory",
	"ccl_custom.setup.quotation_competitor_rates.setup_quotation_competitor_rates",
	"ccl_custom.setup.ccl_dashboard.setup_ccl_dashboard",
	"ccl_custom.setup.core_customizations.sync_core_customizations",
	"ccl_custom.setup.employee_checkin_index.setup_employee_checkin_time_index",
	"ccl_custom.setup.employee_checkin_monthly_matrix.ensure_employee_checkin_monthly_matrix_workspace",
]

doc_events = {
	"User": {
		"before_save": "ccl_custom.setup.sales_price_access.sync_sales_price_role",
	},
	"Employee Checkin": {
		"after_insert": "ccl_custom.attendance_device.sync_attendance_device",
	},
}

override_whitelisted_methods = {
	"frappe.desk.doctype.number_card.number_card.get_result": "ccl_custom.setup.sales_price_access.get_number_card_result",
	"frappe.desk.doctype.number_card.number_card.get_percentage_difference": "ccl_custom.setup.sales_price_access.get_number_card_percentage_difference",
}

from ccl_custom.setup.core_overrides import install_erpnext_overrides

install_erpnext_overrides()

# Uninstallation
# ------------

# before_uninstall = "ccl_custom.uninstall.before_uninstall"
# after_uninstall = "ccl_custom.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ccl_custom.utils.before_app_install"
# after_app_install = "ccl_custom.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ccl_custom.utils.before_app_uninstall"
# after_app_uninstall = "ccl_custom.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "ccl_custom.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "ccl_custom.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ccl_custom.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["ccl_custom.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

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
# 		"ccl_custom.tasks.all"
# 	],
# 	"daily": [
# 		"ccl_custom.tasks.daily"
# 	],
# 	"hourly": [
# 		"ccl_custom.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ccl_custom.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ccl_custom.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "ccl_custom.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "ccl_custom.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ccl_custom.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ccl_custom.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ccl_custom.utils.before_request"]
# after_request = ["ccl_custom.utils.after_request"]

# Job Events
# ----------
# before_job = ["ccl_custom.utils.before_job"]
# after_job = ["ccl_custom.utils.after_job"]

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
# 	"ccl_custom.auth.validate"
# ]

# on_social_login = "ccl_custom.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

