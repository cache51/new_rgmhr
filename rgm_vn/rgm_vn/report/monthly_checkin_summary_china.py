# Copyright (c) 2013, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt, cint
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months,\
	formatdate, to_timedelta, cstr, time_diff, time_diff_in_hours, rounded
import math
from rgm_vn.rgm_vn.report.monthly_checkin_detail_report.monthly_checkin_detail_report import get_result_as_list, get_checkins, get_conditions, truncate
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
			"fieldname": "employee_type",
			"label": _("Emp Type"),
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

	for c_date in daterange(filters["first_day"], filters["last_day"]):
		day = c_date.strftime("%d")
		weekday_name = c_date.strftime("%a")
		for total in ["N","OT1","OT2"]:
			col = {
				"fieldname": "{0}_{1}".format(day, total),
				"label": "{0} {1} {2}".format(day, total, weekday_name),
				"fieldtype": "Data",
				"width": 90
			}
			columns.append(col)
	
	columns += [
		{
			"fieldname": "total_normal_hours_float",
			"label": _("Total Normal Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_ot1_hours_float",
			"label": _("Total OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_ot2_hours_float",
			"label": _("Total OT2 Hours"),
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
			"fieldname": "total_sun_ot2_hours_float",
			"label": _("Total Sun OT2 Hours"),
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
				"fieldname": leave_type.leave_type_short_name,
				"label": leave_type.leave_type_short_name,
				"fieldtype": "Int",
				"width": 50
			},
			{
				"fieldname": leave_type.leave_type_short_name + "-",
				"label": leave_type.leave_type_short_name + "-",
				"fieldtype": "Int",
				"width": 50
			},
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
			"fieldname": "total_breaks_float",
			"label": _("Break (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_short_break_hours_float",
			"label": _("Short Break Hours"),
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
			"fieldname": "total_pregnant_hours_float",
			"label": _("Pregnant (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_support_normal_hours",
			"label": _("Support Normal (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_support_ot1_hours",
			"label": _("Support OT1 (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		#begin Employee Working Hours
		{
			"fieldname": "total_working_normal_hours_float",
			"label": _("CT Normal Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_working_ot1_hours_float",
			"label": _("CT OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_working_ot2_hours_float",
			"label": _("CT OT2 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_working_sun_ot1_hours_float",
			"label": _("CT Sun OT1 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_working_sun_ot2_hours_float",
			"label": _("CT Sun OT2 Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_ct_days",
			"label": _("CT (total days)"),
			"fieldtype": "Int",
			"width": 140
		},
		# end Employee Working Hours
		{
			"fieldname": "total_actual_working_days",
			"label": _("Actual Working (total days)"),
			"fieldtype": "Int",
			"width": 140
		},
		{
			"fieldname": "total_create_product_normal_hours",
			"label": _("Normal working create the product (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_create_product_ot1_hours",
			"label": _("OT1 working create the product (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_actual_create_product_ot_hours",
			"label": _("Actual working hours (include OT) create the product (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "error",
			"label": _("Error"),
			"fieldtype": "Data",
			"width": 80
		},
		{
			"fieldname": "total_non_deduct_attendance_normal_hours",
			"label": _("Non Deduct Attendance Allowance (total hours)"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
	]	
	return columns

def daterange(start_date, end_date):
    for n in range(int ((end_date - start_date).days)+1):
        yield start_date + timedelta(n)

def get_settings(filters, checkin_settings):
	settings_weekday = None
	settings_saturday = None
	settings_sunday = None
	settings_pregnant_weekday = None
	settings_pregnant_saturday = None
	settings_pregnant_sunday = None
	settings_old_weekday = None
	settings_old_saturday = None
	settings_old_sunday = None

	if checkin_settings.weekday:
		settings_weekday = frappe.get_doc("Checkin Shift Type", checkin_settings.weekday)
	if checkin_settings.saturday:
		settings_saturday = frappe.get_doc("Checkin Shift Type", checkin_settings.saturday)
	if checkin_settings.sunday:
		settings_sunday = frappe.get_doc("Checkin Shift Type", checkin_settings.sunday)
	if checkin_settings.pregnant_weekday:
		settings_pregnant_weekday = frappe.get_doc("Checkin Shift Type", checkin_settings.pregnant_weekday)
	if checkin_settings.pregnant_saturday:
		settings_pregnant_saturday = frappe.get_doc("Checkin Shift Type", checkin_settings.pregnant_saturday)
	if checkin_settings.pregnant_sunday:
		settings_pregnant_sunday = frappe.get_doc("Checkin Shift Type", checkin_settings.pregnant_sunday)
	if checkin_settings.old_weekday:
		settings_old_weekday = frappe.get_doc("Checkin Shift Type", checkin_settings.old_weekday)
	if checkin_settings.old_saturday:
		settings_old_saturday = frappe.get_doc("Checkin Shift Type", checkin_settings.old_saturday)
	if checkin_settings.old_sunday:
		settings_old_sunday = frappe.get_doc("Checkin Shift Type", checkin_settings.old_sunday)
	
	settings = frappe._dict()

	for shift in ["weekday", "saturday", "sunday", "pregnant_weekday", "pregnant_saturday", "pregnant_sunday", "old_weekday", "old_saturday", "old_sunday"]:
		settings[shift] = frappe._dict()

		if shift == "weekday":
			settings_shift = settings_weekday
		elif shift == "saturday":
			settings_shift = settings_saturday
		elif shift == "sunday":
			settings_shift = settings_sunday
		elif shift == "pregnant_weekday":
			settings_shift = settings_pregnant_weekday
		elif shift == "pregnant_saturday":
			settings_shift = settings_pregnant_saturday
		elif shift == "pregnant_sunday":
			settings_shift = settings_pregnant_sunday
		elif shift == "old_weekday":
			settings_shift = settings_old_weekday
		elif shift == "old_saturday":
			settings_shift = settings_old_saturday
		elif shift == "old_sunday":
			settings_shift = settings_old_sunday
		
		if settings_shift:
			settings[shift]["off_hours"] = settings_shift.off_hours
	
	return settings	