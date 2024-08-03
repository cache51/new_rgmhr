import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate
import csv
import os

from rgm_vn.utils.employee import get_last_internal_work_history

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

def import_employee_grade():
	frappe.db.auto_commit_on_many_writes = 1
	file_name = "employee_grade_202407.csv"
	country = "Vietnam"
	i = 0

	with open(os.path.join(os.path.dirname(__file__),"uploads",file_name),'r') as file_name:
		file_read = csv.reader(file_name)
		for row in file_read:
			i +=1
			employee_id = row[0].strip()
			grade = row[2].strip()
			

			if frappe.db.exists("Employee", employee_id):
				employee = frappe.get_doc("Employee", employee_id)

				last_internal_work_history = get_last_internal_work_history(employee)

				if last_internal_work_history:
					last_internal_work_history.grade = grade
				else:
					employee.grade = grade
				
				employee.save()

				print(employee_id)
			else:
				print("Not Employee", employee_id)