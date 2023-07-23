# Copyright (c) 2023, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import cstr, cint, getdate

def execute(filters=None):
	if not filters: filters = {}

	filters["to_date"] = getdate(filters["to_date"])
	filters.year = filters.get("to_date").year
	filters.from_date = f"{filters.year}-01-01"
	filters["from_date"] = getdate(filters["from_date"])
	

	columns = get_columns(filters)
	data = get_docs(filters)
	data2 = get_result_as_list(data, filters)

	return columns, data2

def get_result_as_list(data, filters):

	result = []
	list_item = frappe._dict()

	for d in data:
		key = d.employee
		month = d.from_date.month

		if not list_item.get(key):
			list_item[key] = frappe._dict()
			list_item[key]["employee"] = d.employee
			list_item[key]["employee_name"] = d.employee_name
			list_item[key]["department"] = d.department
			list_item[key]["total_leave_days"] = 0

		
		if month not in list_item[key]:
			list_item[key][month] = 0

		list_item[key][month] += d.total_leave_days
		list_item[key]["total_leave_days"] += d.total_leave_days
		
	
	for key in list_item:
		
		item = list_item[key]
		row = frappe._dict({
			"employee" : item.employee,
			"employee_name" : item.employee_name,
			"department" : item.department,
			"total_leave_days" : item.total_leave_days
		})

		for month in range(filters["from_date"].month, filters["to_date"].month+1):
			row[month] = list_item[key].get(month) or 0
		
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

def get_columns(filters):
	columns = [
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Link",
			"options": "Department",
			"width": 200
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
		}
	]

	for month in range(filters["from_date"].month, filters["to_date"].month+1):
			col = {
				"fieldname": "{0}".format(month),
				"label": _("Month {0}").format(month),
				"fieldtype": "Data",
				"width": 90
			}
			columns.append(col)

	columns +=[ 
		{
			"fieldname": "total_leave_days",
			"label": _("{0}").format(filters.year),
			"fieldtype": "Data",
			"width": 90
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
	
	if filters.get("from_date"):
		conditions += " and la.from_date >= '%s'" % filters["from_date"]
	
	if filters.get("to_date"):
		conditions += " and la.to_date <= '%s'" % filters["to_date"]

	return conditions