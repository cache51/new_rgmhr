import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate
from frappe.desk.reportview import validate_args
from rgm_vn.utils.utils import has_role

@frappe.whitelist()
def employee_get_list(doctype="Employee", fields=None, filters=None, order_by=None,
	limit_start=None, limit_page_length=20, parent=None, debug=False, as_dict=True):

	if not has_role("Manufacturing API"):
		return []
	
	doctype = "Employee"
	fields = ["name", "employee_name", "employee_number", "department", "company", "status", "date_of_birth", "date_of_joining"]

	args = frappe._dict(
		doctype=doctype,
		fields=fields,
		filters=filters,
		order_by=order_by,
		limit_start=limit_start,
		limit_page_length=limit_page_length,
		debug=debug,
		as_list=not as_dict,
		ignore_permissions = 1,
	)

	validate_args(args)
	return frappe.get_list(**args)

