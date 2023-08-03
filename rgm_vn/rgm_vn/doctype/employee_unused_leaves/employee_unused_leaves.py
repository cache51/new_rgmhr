# Copyright (c) 2023, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document

class EmployeeUnusedLeaves(Document):
	def autoname(self):		
		self.name = "EUL-{0}-{1}".format(self.year, self.employee)
