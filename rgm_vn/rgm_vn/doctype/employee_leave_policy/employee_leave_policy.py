# Copyright (c) 2023, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document

class EmployeeLeavePolicy(Document):
	def autoname(self):		
		if self.employee_grade:
			self.name = "ELP-{0}-{1}".format(self.department, self.employee_grade)
		else:
			self.name = "ELP-{0}".format(self.department)
			