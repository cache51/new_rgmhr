# Copyright (c) 2013, vincent nguyen and contributors
# For license information, please see license.txt


from __future__ import unicode_literals
import frappe
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months

def execute(filters=None):
	if not filters: filters = {}

	conditions = get_conditions(filters)
	data = get_employees(conditions)

	columns = get_columns()

	return columns, data

def get_columns():
	columns = [
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 150
		},
		{
			"fieldname": "employee_grade",
			"label": _("Grade"),
			"fieldtype": "Link",
			"options": "Employee Grade",
			"width": 150
		},
		{
			"fieldname": "employee",
			"label": _("Employee"),
			"fieldtype": "Link",
			"options": "Employee",
			"width": 150
		},
		{
			"fieldname": "employee_name",
			"label": _("Employee Name"),
			"fieldtype": "Data",
			"width": 200
		},
		{
			"fieldname": "date_of_birth",
			"label": _("Date of Birth"),
			"fieldtype": "Date",
			"width": 200
		},
		{
			"fieldname": "date_of_birth_notification",
			"label": _("Date of Birth (Notification)"),
			"fieldtype": "Date",
			"width": 200
		}

	]
	return columns



def get_employees(conditions):

	query = """SELECT e.department, e.grade as employee_grade, e.name as employee,
			e.employee_name, e.date_of_birth, e.date_of_birth_notification
		FROM `tabEmployee` e
	WHERE 1
	{conditions}	
	""".format(conditions = conditions)

	data = frappe.db.sql(query, as_dict=1, debug=0)

	return data


def get_conditions(filters):
	conditions = ""

	if filters.get("company"):
		conditions += " and e.company = '%s'" % filters["company"]
	
	if filters.get("employee"):
		conditions += " and e.employee = '%s'" % filters["employee"]
	
	if filters.get("employee_status"):
		conditions += " and e.status = '%s'" % filters["employee_status"]

	if filters.get("department"):
		conditions += " and e.department = '%s'" % filters["department"]
		
	if filters.get("from_date"):
		conditions += " and e.date_of_birth_notification >= '%s'" % filters["from_date"]
	
	if filters.get("to_date"):
		conditions += " and e.date_of_birth_notification <= '%s'" % filters["to_date"]

	return conditions
