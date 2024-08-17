# Copyright (c) 2023, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import cstr, cint, getdate, get_last_day, date_diff, add_days, add_years, get_year_ending
from rgm_vn.utils.employee import get_work_historys

ANNUAL_LEAVE_DAYS = 14

def execute(filters=None):
	if not filters: filters = {}

	filters["to_date"] = getdate(filters["to_date"])
	filters.year = filters.get("to_date").year
	filters.from_date = f"{filters.year}-01-01"
	filters["from_date"] = getdate(filters["from_date"])
	filters["end_to_date"] = get_last_day(filters["to_date"])
	filters["end_year_date"] = get_year_ending(filters["to_date"])
	

	columns = get_columns(filters)
	data = get_docs(filters)
	data2 = get_result_as_list(data, filters)

	return columns, data2

	
def get_result_as_list(data, filters):

	work_historys = get_work_historys (filters["from_date"], filters["end_year_date"])

	#filter by employee
	condition_employee = ""
	if filters.get("employee"): 
		condition_employee = """ and e.employee = "{}" """.format(filters.get("employee"))

	annual_allocations = get_annual_allocations()

	leaves_RO = frappe._dict()
	#get list RO, RO1 Leave
	list_leave_RO = frappe.db.sql("""SELECT e.employee, e.from_date, e.to_date, e.leave_type, lt.leave_type_short_name, e.total_leave_days
		FROM `tabLeave Application` e
		JOIN `tabLeave Type` lt ON e.leave_type = lt.name and lt.leave_type_short_name IN ("RO", "RO1")
		WHERE e.docstatus=1 and (from_date between %(from_date)s and %(to_date)s
				or to_date between %(from_date)s and %(to_date)s
				or (from_date < %(from_date)s and to_date > %(to_date)s)) {condition_employee}
	""".format(condition_employee=condition_employee), {
		"from_date" : filters["from_date"],
		"to_date" : filters["end_to_date"],
	}, as_dict=1, debug=0)

	for d in list_leave_RO:
		key = d.employee
		if not key in leaves_RO:
			leaves_RO[key] = frappe._dict()
			leaves_RO[key]["employee"] = d.employee
			leaves_RO[key]["leave_type"] = d.leave_type
			leaves_RO[key]["leave_type_short_name"] = d.leave_type_short_name
			leaves_RO[key]["total_leave_days"] = d.total_leave_days
		else:
			leaves_RO[key]["total_leave_days"] += d.total_leave_days
	
	leaves_OO = frappe._dict()
	#get list O Leave
	list_leave_OO = frappe.db.sql("""SELECT e.employee, e.from_date, e.to_date, e.leave_type, lt.leave_type_short_name, e.total_leave_days
		FROM `tabLeave Application` e
		JOIN `tabLeave Type` lt ON e.leave_type = lt.name and lt.leave_type_short_name IN ("Ô")
		WHERE e.docstatus=1 and (from_date between %(from_date)s and %(to_date)s
				or to_date between %(from_date)s and %(to_date)s
				or (from_date < %(from_date)s and to_date > %(to_date)s)) {condition_employee}
	""".format(condition_employee=condition_employee), {
		"from_date" : filters["from_date"],
		"to_date" : filters["end_to_date"],
	}, as_dict=1, debug=0)

	for d in list_leave_OO:
		key = d.employee
		if not key in leaves_OO:
			leaves_OO[key] = frappe._dict()
			leaves_OO[key]["employee"] = d.employee
			leaves_OO[key]["leave_type"] = d.leave_type
			leaves_OO[key]["leave_type_short_name"] = d.leave_type_short_name
			leaves_OO[key]["total_leave_days"] = d.total_leave_days
		else:
			leaves_OO[key]["total_leave_days"] += d.total_leave_days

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
			list_item[key]["employee_grade"] = d.employee_grade
			list_item[key]["total_leave_days"] = 0
			list_item[key]["date_of_joining"] = d.date_of_joining if d.date_of_joining > filters["from_date"] else filters["from_date"]
			list_item[key]["date_of_joining_real"] = d.date_of_joining_real
			list_item[key]["relieving_date"] = d.relieving_date
		
		if month not in list_item[key]:
			list_item[key][month] = 0

		list_item[key][month] += d.total_leave_days
		list_item[key]["total_leave_days"] += d.total_leave_days
		
	employees = get_employees(filters)

	for employee in employees:
		key = employee.employee		

		if list_item.get(key):
			item = list_item[key]
		else:
			item = employee
			
		item.date_of_joining = item.date_of_joining if item.date_of_joining > filters["from_date"] else filters["from_date"]
		# get annual_leave_days from annual_allocations
		annual_leave_days = get_annual_leave_days(annual_allocations, item, filters["from_date"], filters["end_year_date"], work_historys)

		row = frappe._dict({
			"employee" : item.employee,
			"employee_name" : item.employee_name,
			"department" : item.department,
			"employee_grade" : item.employee_grade,
			"total_leave_days" : item.total_leave_days,
			"unused_leaves" : 0,
			"unused_leaves_last_year" : employee.unused_leaves_last_year or 0,
			"real_annual_leave_days" : 0,
			"date_of_joining": item.date_of_joining,
			"date_of_joining_real": item.date_of_joining_real,
			"end_to_date": item.relieving_date if item.relieving_date and item.relieving_date < filters["end_to_date"] else filters["end_to_date"],
			"annual_leave_days": annual_leave_days,
			"total_leave_days_RO" : leaves_RO[key]["total_leave_days"] if key in leaves_RO else 0,
			"total_leave_days_OO" : leaves_OO[key]["total_leave_days"] if key in leaves_OO else 0
		})

		# not count leave RO and OO
		not_count_work_days = 0
		work_days = date_diff(row["end_to_date"],row["date_of_joining"])
		real_work_days = work_days
		if leaves_RO.get(key) and leaves_RO[key]["total_leave_days"] > 30:
			real_work_days = real_work_days - leaves_RO[key]["total_leave_days"]
			not_count_work_days += leaves_RO[key]["total_leave_days"] 
		
		if leaves_OO.get(key) and leaves_OO[key]["total_leave_days"] > 60:
			real_work_days = real_work_days - leaves_OO[key]["total_leave_days"]
			not_count_work_days += leaves_OO[key]["total_leave_days"] 
		
		#over 5 years add 1 day, 10 years add 2 days
		five_years_leave_days_count = 0
		five_years_leave_days = (date_diff(row["end_to_date"],row["date_of_joining_real"])//365)//5
		
		if five_years_leave_days > 0:
			row["five_years_leave_days"] = five_years_leave_days
			# five_years_leave_days_count = round(work_days/365*five_years_leave_days,0)
			five_years_leave_days_count = five_years_leave_days
			
			# 0.5 => round to 1 this time employee can get leave
			row["five_years_leave_date"] =  add_days(add_years(row["date_of_joining_real"], 5*five_years_leave_days), (0.5 * 365 / five_years_leave_days)+1) 
			
			if row["end_to_date"] >= row["five_years_leave_date"]:
				row["annual_leave_days"] += five_years_leave_days_count

		row["real_annual_leave_days"] = round(real_work_days/365*row["annual_leave_days"],0)
		row["unused_leaves"] = row["unused_leaves_last_year"] + row["real_annual_leave_days"] - row["total_leave_days"]


		for month in range(filters["from_date"].month, filters["to_date"].month+1):
			if list_item.get(key):
				row["month_{}".format(month)] = list_item[key].get(month) or 0
			else:
				row["month_{}".format(month)] = 0
		
		result.append(row)
	
	return result

def get_employees(filters):
	conditions = get_conditions_employee(filters)

	query = """SELECT e.name as employee, "" as from_date, 0 as total_leave_days,
			e.employee_name, e.department, e.date_of_joining as date_of_joining_real, e.date_of_joining, e.grade as employee_grade,
			ul.unused_leaves as unused_leaves_last_year, e.relieving_date
		FROM `tabEmployee` e
		LEFT JOIN `tabEmployee Unused Leaves` ul ON ul.employee = e.name and ul.year= %(last_year)s 
	WHERE 1
	{conditions}	
	""".format(conditions = conditions)

	data = frappe.db.sql(query,{
        "last_year": filters.year - 1,
    }, as_dict=1, debug=0)

	return data

def get_docs(filters):
	conditions = get_conditions(filters)

	query = """SELECT la.employee, la.from_date, la.total_leave_days,
			e.employee_name, e.department, e.date_of_joining as date_of_joining_real, e.date_of_joining, e.grade as employee_grade,
			ul.unused_leaves as unused_leaves_last_year, e.relieving_date
		FROM `tabLeave Application` la
		JOIN `tabEmployee` e ON e.name = la.employee
		LEFT JOIN `tabEmployee Unused Leaves` ul ON ul.employee = la.employee and ul.year= %(last_year)s 
	WHERE la.docstatus=1
	{conditions}	
	""".format(conditions = conditions)

	data = frappe.db.sql(query,{
        "last_year": filters.year - 1,
    }, as_dict=1, debug=0)

	return data

def get_columns(filters):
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
		}
	]

	for month in range(filters["from_date"].month, filters["to_date"].month+1):
			col = {
				"fieldname": "month_{0}".format(month),
				"label": _("Month {0}").format(month),
				"fieldtype": "Data",
				"width": 90
			}
			columns.append(col)

	columns +=[ 
		{
			"fieldname": "total_leave_days",
			"label": _("Phép đã nghỉ {0}").format(filters.year),
			"fieldtype": "Data",
			"width": 180
		},
		{
			"fieldname": "unused_leaves",
			"label": _("Phép tồn {}-{}").format(filters.year-1, filters.year),
			"fieldtype": "Data",
			"width": 180
		},
		{
			"fieldname": "unused_leaves_last_year",
			"label": _("Phép tồn {}").format(filters.year-1),
			"fieldtype": "Data",
			"width": 180
		},
		{
			"fieldname": "real_annual_leave_days",
			"label": _("Phép năm {0}").format(filters.year),
			"fieldtype": "Data",
			"width": 180
		},
		{
			"fieldname": "date_of_joining_real",
			"label": _("Ngày gia nhập"),
			"fieldtype": "Date",
			"width": 120
		},
		{
			"fieldname": "date_of_joining",
			"label": _("Ngày bắt đầu tính F"),
			"fieldtype": "Date",
			"width": 150
		},
		{
			"fieldname": "end_to_date",
			"label": _("Tháng chốt"),
			"fieldtype": "Date",
			"width": 120
		},
		{
			"fieldname": "annual_leave_days",
			"label": _("Phép cả năm"),
			"fieldtype": "Data",
			"width": 120
		},
		{
			"fieldname": "five_years_leave_date",
			"label": _("Thời gian dùng F thâm niên"),
			"fieldtype": "Date",
			"width": 150
		},
		{
			"fieldname": "five_years_leave_days",
			"label": _("Phép 5 năm"),
			"fieldtype": "Data",
			"width": 120
		},
		{
			"fieldname": "total_leave_days_RO",
			"label": _("Nghỉ RO"),
			"fieldtype": "Data",
			"width": 120
		},
		{
			"fieldname": "total_leave_days_OO",
			"label": _("Nghỉ Ố"),
			"fieldtype": "Data",
			"width": 120
		},
	]

	return columns


def get_conditions(filters):
	conditions = ""

	if filters.get("company"):
		conditions += " and la.company = '%s'" % filters["company"]
	
	if filters.get("employee"):
		conditions += " and e.employee = '%s'" % filters["employee"]
	
	if filters.get("employee_status"):
		conditions += " and e.status = '%s'" % filters["employee_status"]

	if filters.get("department"):
		conditions += " and e.department = '%s'" % filters["department"]
	
	if filters.get("leave_type"):
		conditions += " and la.leave_type = '%s'" % filters["leave_type"]
	
	if filters.get("from_date"):
		conditions += " and la.from_date >= '%s'" % filters["from_date"]
	
	if filters.get("to_date"):
		conditions += " and la.to_date <= '%s'" % filters["to_date"]

	return conditions

def get_conditions_employee(filters):
	conditions = ""

	if filters.get("employee"):
		conditions += " and e.employee = '%s'" % filters["employee"]
	
	if filters.get("employee_status"):
		conditions += " and e.status = '%s'" % filters["employee_status"]

	if filters.get("department"):
		conditions += " and e.department = '%s'" % filters["department"]

	return conditions

def get_annual_allocations():
	employee_Leave_policy_list = frappe.get_list("Employee Leave Policy", fields=['*'], as_list=0)
	annual_allocations = frappe._dict()
	for d in employee_Leave_policy_list:
		if not annual_allocations.get(d.department):
			annual_allocations[d.department] = frappe._dict()
		annual_allocations[d.department][d.employee_grade or "None"] = d.annual_allocation
	return annual_allocations

def get_annual_leave_days(annual_allocations, employee, from_date, to_date, work_historys):
	total_annual_leave_days = 0
	departments  = []

	if work_historys.get(employee.employee):
		for work_history in work_historys[employee.employee]:
			department = frappe._dict({
				"from_date": work_history.from_date if getdate(work_history.from_date) > getdate(from_date) else from_date,
				"to_date": work_history.to_date if getdate(work_history.to_date) < getdate(to_date) and work_history.to_date else to_date,
				"designation": work_history.designation,
				"department": work_history.department,
				"grade": work_history.grade,
				"total_days" : 0 
			})
			department.total_days = date_diff(department.to_date,department.from_date) + 1

			# get annual_leave_days from annual_allocations
			annual_leave_days = None
			if annual_allocations.get(department["department"]):
				if annual_allocations.get(department["department"]).get(department["grade"]):
					annual_leave_days = annual_allocations.get(department["department"]).get(department["grade"])
				else:
					annual_leave_days = annual_allocations.get(department["department"]).get("None")
			
			if not annual_leave_days:
				annual_leave_days = ANNUAL_LEAVE_DAYS

			department.annual_leave_days = annual_leave_days * department.total_days / 365

			total_annual_leave_days += department.annual_leave_days

			departments.append(department)	
	else:
		annual_leave_days = None
		if annual_allocations.get(employee.department):
			if annual_allocations.get(employee.department).get(employee.employee_grade):
				annual_leave_days = annual_allocations.get(employee.department).get(employee.employee_grade)
			else:
				annual_leave_days = annual_allocations.get(employee.department).get("None")
		
		if not annual_leave_days:
			annual_leave_days = ANNUAL_LEAVE_DAYS
		
		total_annual_leave_days = annual_leave_days
	
	return round(total_annual_leave_days)