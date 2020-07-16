# Copyright (c) 2013, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months,\
	formatdate, to_timedelta, cstr, time_diff, time_diff_in_hours, rounded
import math
from rgm_vn.rgm_vn.report.monthly_checkin_detail_report.monthly_checkin_detail_report import get_result_as_list, get_checkins, get_conditions

def execute(filters=None):
	if not filters: filters = {}
	
	conditions, filters = get_conditions(filters)
	columns = get_columns()

	data = get_checkins(conditions, filters)
	data = get_result_as_list(data, filters)

	return columns, data

def get_columns():
	return [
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
			"fieldname": "employee_number",
			"label": _("Emp No"),
			"fieldtype": "Data",
			"width": 100
		},
		{
			"fieldname": "c_day",
			"label": _("Day"),
			"fieldtype": "Data",
			"width": 40
		},
		{
			"fieldname": "c_date",
			"label": _("Date"),
			"fieldtype": "Date",
			"width": 80
		},	
		{
			"fieldname": "all_checkin",
			"label": _("All Checkin"),
			"fieldtype": "Data",
			"width": 230
		},	
		{
			"fieldname": "duty_in",
			"label": _("Duty In"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "break_out_1",
			"label": _("Break Out 1"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "break_in_1",
			"label": _("Break In 1"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "lunch_out",
			"label": _("Lunch Out"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "lunch_in",
			"label": _("Lunch In"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "break_out_2",
			"label": _("Break Out 2"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "break_in_2",
			"label": _("Break In 2"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "duty_out",
			"label": _("Duty Out"),
			"fieldtype": "Link",
			"options": "Employee Checkin",
			"width": 80
		},
		{
			"fieldname": "morning_float",
			"label": _("Morning"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "lunch_float",
			"label": _("Lunch"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "breaks_float",
			"label": _("Breaks"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "evening_float",
			"label": _("Evening"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "total_hours_float",
			"label": _("Total Hours"),
			"precision": 2,
			"fieldtype": "Float",
			"width": 80
		},
		{
			"fieldname": "full_duty",
			"label": _("Full Duty"),
			"precision": 1,
			"fieldtype": "Float",
			"width": 80
		},
		{
			"fieldname": "normal_hours_float",
			"label": _("Normal Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "ot1_hours_float",
			"label": _("OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "ot2_hours_float",
			"label": _("OT2 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "sun_ot1_hours_float",
			"label": _("Sun OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "sun_ot2_hours_float",
			"label": _("Sun OT2 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 80
		},
		{
			"fieldname": "late_in",
			"label": _("Late In"),
			"fieldtype": "Data",
			"width": 80
		},
		{
			"fieldname": "early_out",
			"label": _("Early Out"),
			"fieldtype": "Data",
			"width": 80
		},
		{
			"fieldname": "error",
			"label": _("Error"),
			"fieldtype": "Data",
			"width": 80
		}
	]