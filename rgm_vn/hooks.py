# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from . import __version__ as app_version

app_name = "rgm_vn"
app_title = "RGM VN"
app_publisher = "vinhnguyen.t090@gmail.com"
app_description = "RGM VN"
app_icon = "octicon octicon-file-directory"
app_color = "grey"
app_email = "vinhnguyen.t090@gmail.com"
app_license = "MIT"
app_logo_url = "/assets/rgm_vn/images/rgm_logo.svg"
email_brand_image = "assets/rgm_vn/images/rgm_logo.png"

website_context = {
	"favicon": 	"/assets/rgm_vn/images/rgm_logo.svg",
	"splash_image": "/assets/rgm_vn/images/rgm_logo.svg"
}

jenv = {
	"methods": [
		"get_workflow_action_url:frappe.workflow.doctype.workflow_action.workflow_action.get_workflow_action_url"
	]
}

fixtures = [
    # {
	#     "doctype": "Leave Type",
    #     "filters": { "name" : ["LIKE", "%RDN"] }
    # },
    {
	    "doctype": "Checkin Shift Type",
        "filters": { "creation" : [">=", "2020-10-01"] }
    }
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/rgm_vn/css/rgm_vn.css"
# app_include_js = "/assets/rgm_vn/js/rgm_vn.js"

# include js, css files in header of web template
# web_include_css = "/assets/rgm_vn/css/rgm_vn.css"
# web_include_js = "/assets/rgm_vn/js/rgm_vn.js"

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
    "Employee": "custom_scripts/employee_custom.js",
    "Employee Pregnant": "custom_scripts/employee_pregnant.js",
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Website user home page (by function)
# get_website_user_home_page = "rgm_vn.utils.get_home_page"

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Installation
# ------------

# before_install = "rgm_vn.install.before_install"
# after_install = "rgm_vn.install.after_install"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "rgm_vn.notifications.get_notification_config"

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

doc_events = {
    "Employee": {
		"validate": "rgm_vn.utils.employee.validate"
	},
	"Employee Checkin": {
		"validate": "rgm_vn.utils.employee_checkin.validate"
	}
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"rgm_vn.tasks.all"
# 	],
# 	"daily": [
# 		"rgm_vn.tasks.daily"
# 	],
# 	"hourly": [
# 		"rgm_vn.tasks.hourly"
# 	],
# 	"weekly": [
# 		"rgm_vn.tasks.weekly"
# 	]
# 	"monthly": [
# 		"rgm_vn.tasks.monthly"
# 	]
# }

# Testing
# -------

# before_tests = "rgm_vn.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "rgm_vn.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "rgm_vn.task.get_dashboard_data"
# }

