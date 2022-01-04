# Copyright (c) 2013, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt, cint
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months,\
	formatdate, to_timedelta, cstr, time_diff, time_diff_in_hours, rounded
import math
from rgm_vn.rgm_vn.report.monthly_checkin_detail_report.monthly_checkin_detail_report import get_result_as_list, get_checkins, get_conditions, truncate, daterange
from calendar import monthrange
from datetime import timedelta
from erpnext.hr.doctype.leave_application.leave_application \
	import get_leave_balance_on, get_leaves_for_period, get_holiday_list_for_employee

def get_columns(filters, list_leave_type):
	
	columns = [
		{
			"fieldname": "employee",
			"label": _("Id"),
			"fieldtype": "Link",
			"options": "Employee",
			"width": 150
		},
		{
			"fieldname": "employee_name",
			"label": _("Name"),
			"fieldtype": "Data",
			"width": 150
		},
		{
			"fieldname": "department",
			"label": _("Department"),
			"fieldtype": "Data",
			"width": 150
		},
		{
			"fieldname": "designation",
			"label": _("Designation"),
			"fieldtype": "Data",
			"width": 150
		},
		{
			"fieldname": "employee_number",
			"label": _("Emp No"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "date_of_joining",
			"label": _("Date of Joining"),
			"fieldtype": "Date",
			"width": 80
		}		
	]
	
	columns += [
		{
			"fieldname": "total_ot1_hours_float",
			"label": _("Total OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_sun_ot1_hours_float",
			"label": _("Total Sun OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_total_hours_float",
			"label": _("Total Working Hours"),
			"precision": 2,
			"fieldtype": "Float",
			"width": 140
		}
	]

	for leave_type in list_leave_type:
		columns += [
			{
				"fieldname": leave_type.leave_type_short_name + "_total_days",
				"label": leave_type.leave_type_short_name + " (total days)",
				"fieldtype": "Int",
				"width": 100
			},
			{
				"fieldname": leave_type.leave_type_short_name + "_total_hours",
				"label": leave_type.leave_type_short_name + " (total hours)",
				"fieldtype": "Float",
				"precision": 2,
				"width": 100
			},
		]

	columns += [
		{
			"fieldname": "all_leave_total_hours",
			"label": _("All Leave (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_break_in_out_hours_float",
			"label": _("Break in-out (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_actual_working_days",
			"label": _("Actual Working (total days)"),
			"fieldtype": "Int",
			"width": 140
		}		
	]	
	return columns