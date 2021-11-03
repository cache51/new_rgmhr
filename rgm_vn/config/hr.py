from __future__ import unicode_literals
from frappe import _

def get_data():
	return [
		{
			"label": _("Employee"),
			"items": [
				{
					"type": "doctype",
					"name": "Employee Pregnant"
				},
				{
					"type": "doctype",
					"name": "Employee Support Hours"
				},
				{
					"type": "doctype",
					"name": "Non Deduct Attendance Allowance"
				},
				{
					"type": "doctype",
					"name": "Employee Working Hours"
				}
			]
		},
		{
			"label": _("Attendance"),
			"icon": "fa fa-list",
			"items": [
				{
					"type": "report",
					"is_query_report": True,
					"name": "Monthly Checkin Detail Report",
					"doctype": "Employee Checkin"
				},
				{
					"type": "report",
					"is_query_report": True,
					"name": "Monthly Checkin Summary Report",
					"doctype": "Employee Checkin"
				},
				{
					"type": "report",
					"is_query_report": True,
					"name": "Overtime Summary Report",
					"doctype": "Employee Checkin"
				},
				{
					"type": "report",
					"is_query_report": True,
					"name": "Weekly Overtime Summary Report",
					"doctype": "Employee Checkin"
				},
				{
					"type": "doctype",
					"label": _("Delete Employee Checkin"),
					"name": "Delete Employee Checkin",
				},
			]
		},
		{
			"label": _("Settings"),
			"icon": "fa fa-cog",
			"items": [
				{
					"type": "doctype",
					"name": "Checkin Shift Type",
				},
				{
					"type": "doctype",
					"name": "Checkin Settings",
				}
			]
		},
	]
