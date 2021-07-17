import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate

def rename(naming_series="R.#####"):

	like_name = None
	
	if naming_series=="R.#####":
		like_employee_number = "R0%"
	elif naming_series=="RGM.##":
		like_employee_number = "RGM%"

	if not like_employee_number:
		print("Error: not support this Naming Series")
		return

	employees = frappe.db.sql("""select name, employee_number from `tabEmployee`
        where employee_number LIKE %(like_employee_number)s 
			and name != employee_number 
		order by employee_number asc 
		limit 100 """,
		{
			"like_employee_number" : like_employee_number
		}, as_dict=1)

	for employee in employees:
		frappe.rename_doc("Employee", employee.name, employee.employee_number)
		print(employee.name, employee.employee_number)

	frappe.db.sql("""update `tabEmployee` 
		set naming_series = %(naming_series)s, employee = name
		where employee_number LIKE %(like_employee_number)s  and name != employee_number""",
		{
			"like_employee_number" : like_employee_number,
			"naming_series" : naming_series
		})
	
	print("Done")