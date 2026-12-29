app_name = "fluorotech_custom"
app_title = "Fluorotech"
app_publisher = "Trupti Ninghot"
app_description = "Fluorotech"
app_email = "trupti@mail.hybrowlabs.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "fluorotech_custom",
# 		"logo": "/assets/fluorotech_custom/logo.png",
# 		"title": "Fluorotech",
# 		"route": "/fluorotech_custom",
# 		"has_permission": "fluorotech_custom.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/fluorotech_custom/css/fluorotech_custom.css"
# app_include_js = "/assets/fluorotech_custom/js/fluorotech_custom.js"

# include js, css files in header of web template
# web_include_css = "/assets/fluorotech_custom/css/fluorotech_custom.css"
# web_include_js = "/assets/fluorotech_custom/js/fluorotech_custom.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "fluorotech_custom/public/scss/website"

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


doctype_js = {
    "Work Order": "public/js/work_order.js",
    "BOM": "public/js/bom.js",
    "Item": "public/js/item.js",
    "Sales Order": "public/js/sales_order.js",
    "Production Plan": "public/js/production_plan.js",
    "Stock Entry": "public/js/stock_entry.js",
    "Quality Inspection": "public/js/quality_inspection.js",
    "Job Card": "public/js/job_card.js",
    "Purchase Receipt": "public/js/purchase_receipt.js",
    "Delivery Note": "public/js/delivery_note.js",
    "Material Request": "public/js/material_request.js"
}


# doc_events = {
#     "Work Order": {
#         "before_insert": "fluorotech_custom.config.py.work_order.set_job_numbers"
#     }
# }

doc_events = {
    "Work Order": {
        "before_insert": "fluorotech_custom.config.py.work_order.set_job_number_from_pp"
    },
    "Quality Inspection": {
        "on_submit": "fluorotech_custom.fluorotech.doctype.finish_stock.finish_stock.on_quality_inspection_submit"
    },
    "Stock Entry": {
        "on_submit": "fluorotech_custom.config.py.stock_entry.update_work_order_transfer_status",
        "on_cancel": "fluorotech_custom.config.py.stock_entry.update_work_order_transfer_status",
    }
}

override_whitelisted_methods = {
    "erpnext.buying.doctype.purchase_order.purchase_order.make_purchase_receipt": "fluorotech_custom.config.py.purchase_receipt.make_purchase_receipt",
    "erpnext.manufacturing.doctype.work_order.work_order.make_stock_entry": "fluorotech_custom.config.py.stock_entry.make_stock_entry_with_transfer_check",
    "frappe.desk.query_report.export_query": "fluorotech_custom.config.py.export_override.export_query",
}
# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "fluorotech_custom/public/icons.svg"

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

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "fluorotech_custom.utils.jinja_methods",
# 	"filters": "fluorotech_custom.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "fluorotech_custom.install.before_install"
# after_install = "fluorotech_custom.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "fluorotech_custom.uninstall.before_uninstall"
# after_uninstall = "fluorotech_custom.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "fluorotech_custom.utils.before_app_install"
# after_app_install = "fluorotech_custom.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "fluorotech_custom.utils.before_app_uninstall"
# after_app_uninstall = "fluorotech_custom.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "fluorotech_custom.notifications.get_notification_config"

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

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

override_doctype_class = {
	"Job Card": "fluorotech_custom.config.py.override.CustomJobCard",
    "Stock Entry": "fluorotech_custom.config.py.override.CustomStockEntry",
    "Production Plan": "fluorotech_custom.config.py.override.CustomProductionPlan"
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
# 		"fluorotech_custom.tasks.all"
# 	],
# 	"daily": [
# 		"fluorotech_custom.tasks.daily"
# 	],
# 	"hourly": [
# 		"fluorotech_custom.tasks.hourly"
# 	],
# 	"weekly": [
# 		"fluorotech_custom.tasks.weekly"
# 	],
# 	"monthly": [
# 		"fluorotech_custom.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "fluorotech_custom.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "fluorotech_custom.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "fluorotech_custom.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["fluorotech_custom.utils.before_request"]
# after_request = ["fluorotech_custom.utils.after_request"]

# Job Events
# ----------
# before_job = ["fluorotech_custom.utils.before_job"]
# after_job = ["fluorotech_custom.utils.after_job"]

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
# 	"fluorotech_custom.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

