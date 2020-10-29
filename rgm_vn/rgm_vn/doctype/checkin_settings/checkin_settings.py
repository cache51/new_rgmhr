# -*- coding: utf-8 -*-
# Copyright (c) 2020, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
# import frappe
from frappe.model.document import Document

class CheckinSettings(Document):
	def validate(self):
		for day in self.days:
			if not day.to_date and day.from_date:
				day.to_date = day.from_date
			if day.from_date > day.to_date:
				day.to_date = day.from_date
