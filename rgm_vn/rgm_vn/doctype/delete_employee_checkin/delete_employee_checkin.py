# -*- coding: utf-8 -*-
# Copyright (c) 2021, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import msgprint, _
from frappe.model.document import Document

class DeleteEmployeeCheckin(Document):
	pass


@frappe.whitelist()
def delete_checkin(checkin_date):
	frappe.only_for("System Manager")
	
	count = frappe.db.sql("""SELECT COUNT(*) FROM `tabEmployee Checkin`  WHERE DATE(time) = %(checkin_date)s """,{
		"checkin_date": checkin_date
	})[0][0] or 0
	
	# Delete
	if count > 0:
		frappe.db.sql("""DELETE FROM `tabEmployee Checkin` WHERE DATE(time) = %(checkin_date)s """,{
			"checkin_date": checkin_date
		})
		
	return (_("Successfully Deleted {0} rows").format(count))
