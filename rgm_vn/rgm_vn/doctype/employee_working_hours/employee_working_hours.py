# -*- coding: utf-8 -*-
# Copyright (c) 2021, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
# import frappe
from frappe.model.document import Document

class EmployeeWorkingHours(Document):
	def validate(self):
		if self.from_date and (not self.to_date or self.to_date < self.from_date):
			self.to_date = self.from_date