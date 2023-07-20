# Copyright (c) 2023, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _

from erpnext.hr.doctype.leave_application.leave_application import get_leave_details
from erpnext.hr.report.employee_leave_balance.employee_leave_balance import (
	get_department_leave_approver_map,
)


def execute(filters=None):
	columns = get_columns()
	data = get_docs(filters)
	data2 = get_result_as_list(data, filters)

	return columns, data2

def get_result_as_list(data, filters):

	result = []
	list_item = frappe._dict()

	for d in data:
		key = d.employee

		if not list_item.get(key):
			list_item[key] = frappe._dict()
			list_item[key]["employee"] = d.employee
			list_item[key]["employee_name"] = d.employee_name
			list_item[key]["department"] = d.department
			list_item[key]["total_leave_days"] = 0
		
		list_item[key]["total_leave_days"] += d.total_leave_days
	
	for key in list_item:
		
		item = list_item[key]
		row = frappe._dict({
			"employee" : item.employee,
			"employee_name" : item.employee_name,
			"department" : item.department,
			"total_leave_days" : item.total_leave_days
		})
		
		result.append(row)
	
	return result

	



def get_docs(filters):
	conditions = get_conditions(filters)

	query = """SELECT la.employee, la.from_date, la.total_leave_days,
			e.employee_name, e.department
		FROM `tabLeave Application` la
		JOIN `tabEmployee` e ON e.name = la.employee
	WHERE la.docstatus=1
	%s	
	""" %(conditions)	

	data = frappe.db.sql(query, as_dict=1, debug=0)

	return data

def get_columns():
	columns = [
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
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 200
		},
		{
			"fieldname": "total_leave_days",
			"label": _("Total Leave Days"),
			"fieldtype": "Float",
			"width": 150
		},
	]

	return columns


def get_conditions(filters):
	conditions = ""

	if filters.get("company"):
		conditions += " and la.company = '%s'" % filters["company"]
	
	if filters.get("employee"):
		conditions += " and la.employee = '%s'" % filters["employee"]

	if filters.get("department"):
		conditions += " and e.department = '%s'" % filters["department"]
	
	if filters.get("leave_type"):
		conditions += " and la.leave_type = '%s'" % filters["leave_type"]

	return conditions