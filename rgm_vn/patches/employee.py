import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate

def copy_contract_history():
	frappe.db.auto_commit_on_many_writes = 1

	employees = frappe.get_all("Employee", filters = {"contract_type":["is", "set"] }, fields=["name"])
	
	for employee in employees:
		try:
			employee_doc = frappe.get_doc("Employee", employee.name)
			employee_doc.set("contract_history",[
				{
					"contract_no": employee_doc.contract_no,
					"contract_type": employee_doc.contract_type,
					"from_date": employee_doc.probation_time_from,
					"to_date": employee_doc.probation_time_to,
				}
			])
			employee_doc.flags.ignore_mandatory = True
			employee_doc.save(ignore_permissions=True)
		except Exception as e:
			print("Error", employee.name)
	
	print("Total", len(employees))