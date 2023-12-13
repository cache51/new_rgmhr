import frappe
import json
import re
from frappe import _, msgprint, throw

def get_employee(user=None):
	if not user:
		user = frappe.session.user
	return frappe.get_value("Employee", {"user_id": user}, "name") or None

@frappe.whitelist()
def has_role(role, user=None):
	if not user:
		user = frappe.session.user

	if user == "Guest" or user == "Administrator":
		return 0

	roles = frappe.get_roles(user)
	if role in roles:
		return 1

	return 0
@frappe.whitelist()
def convert_number(number):
	if number:
		return re.sub("[^\d]+","", number)
	else:
		return number