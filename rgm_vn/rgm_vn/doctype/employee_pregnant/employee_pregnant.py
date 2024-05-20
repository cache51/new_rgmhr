# -*- coding: utf-8 -*-
# Copyright (c) 2020, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
from rgm_vn.utils.constants import LEAVE_TYPE_KT, COMPANY, LEAVE_TYPE_KT_DAYS

class EmployeePregnant(Document):
	def validate(self):
	# create Kham thai Leave Allocation
		if self.lmp_day and self.pdue_date:
			if not frappe.db.exists("Leave Allocation", {"reference_type":self.doctype, "reference_name":self.name, "docstatus": ["!=", 2]}):
				la_doc = frappe.new_doc('Leave Allocation')
				la_doc.reference_type = self.doctype
				la_doc.reference_name = self.name
				la_doc.from_date = self.lmp_day
				la_doc.to_date = self.pdue_date
				la_doc.leave_type = LEAVE_TYPE_KT
				la_doc.new_leaves_allocated = LEAVE_TYPE_KT_DAYS
				la_doc.company = COMPANY
				la_doc.employee = self.employee

				la_doc.insert(ignore_permissions=True)
				la_doc.submit()

				self.la_kt = la_doc.name
