# Copyright (c) 2013, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt, cint
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months,\
	formatdate, to_timedelta, cstr, time_diff, time_diff_in_hours, rounded, get_first_day_of_week
import math
from rgm_vn.rgm_vn.report.monthly_checkin_detail_report.monthly_checkin_detail_report import get_result_as_list, get_checkins

def execute(filters=None):
	if not filters: filters = {}
	
	# set filters
	filters.report_date = getdate(filters.report_date or nowdate())
	month = cstr(filters.report_date.month)
	year = cstr(filters.report_date.year)

	# get range date
	if(filters.period=="Week"):
		filters["first_day"] = get_first_day_of_week(filters.report_date)
		filters["last_day"] = add_days(filters["first_day"], 6)
		
	if(filters.period=="Month"):
		filters["first_day"] = get_first_day(filters.report_date)
		filters["last_day"] = get_last_day(filters.report_date)
	
	if(filters.period=="Year"):
		filters["first_day"] = getdate('{0}-01-01'.format(year))
		filters["last_day"] =  getdate('{0}-12-31'.format(year))

	filters["last_day"] = filters.report_date
	
	conditions, filters = get_conditions(filters)

	columns = get_columns(filters)
	data = get_checkins(conditions, filters)
	data = get_result_as_list(data, filters)

	result = []
	data_sum = frappe._dict()
	for d in data:
		c_day =  d["c_date"].strftime("%a")
		c_d = d["c_date"].strftime("%d")
		c_d_nc = c_d + "_" + "NC"
		c_d_tc = c_d + "_" + "TC"
		c_d_ca3 = c_d + "_" + "CA3"
		key =  d["employee"]
		if not data_sum.get(key):
			data_sum[key] = frappe._dict()
		
			data_sum[key]["employee"] = d.employee
			data_sum[key]["employee_name"] = d.employee_name
			data_sum[key]["department"] = d.department
			data_sum[key]["employee_number"] = d.employee_number
			data_sum[key]["total_normal_hours_float"] = 0
			data_sum[key]["total_ot1_hours_float"] = 0
			data_sum[key]["total_ot2_hours_float"] = 0
			data_sum[key]["total_sun_ot1_hours_float"] = 0
			data_sum[key]["total_sun_ot2_hours_float"] = 0
			data_sum[key]["total_total_hours_float"] = 0
			data_sum[key]["total_ot_hours_float"] = 0
		
		if c_day != "Sun":
			data_sum[key][c_d_nc] = d.normal_hours_float
			data_sum[key][c_d_tc] = d.ot1_hours_float
			data_sum[key][c_d_ca3] = d.ot2_hours_float
		else:
			data_sum[key][c_d_nc] = d.normal_hours_float
			data_sum[key][c_d_tc] = d.sun_ot1_hours_float
			data_sum[key][c_d_ca3] = d.sun_ot2_hours_float
		
		
		data_sum[key]["total_ot1_hours_float"] += d.ot1_hours_float
		data_sum[key]["total_ot2_hours_float"] += d.ot2_hours_float
		data_sum[key]["total_sun_ot1_hours_float"] += d.sun_ot1_hours_float
		data_sum[key]["total_sun_ot2_hours_float"] += d.sun_ot2_hours_float
		
		data_sum[key]["total_normal_hours_float"] += d.normal_hours_float
		data_sum[key]["total_ot_hours_float"] += d.ot1_hours_float + d.ot2_hours_float + d.sun_ot1_hours_float + d.sun_ot2_hours_float
		data_sum[key]["total_total_hours_float"] += d.total_hours_float

	if not filters.over_week:
		filters.over_week = 0
	
	if not filters.over_month:
		filters.over_month = 0
	
	if not filters.over_year:
		filters.over_year = 0

	for employee in data_sum:
		if(
			(filters.period=="Week" and data_sum[employee]["total_ot_hours_float"] >= filters.over_week)
			or (filters.period=="Month" and data_sum[employee]["total_ot_hours_float"] >= filters.over_month) 
			or (filters.period=="Year" and data_sum[employee]["total_ot_hours_float"] >= filters.over_year) 
		):
			result.append(data_sum[employee])
		


	return columns, result

def get_conditions(filters):
	conditions = " "

	filters["from_date"] = filters["first_day"]
	filters["to_date"] = add_days(filters["last_day"], 1)

	conditions = " and date(c.time) >= %(from_date)s and date(c.time) <= %(to_date)s"

	if filters.get("company"): conditions += " and e.company = %(company)s"
	if filters.get("employee"): conditions += " and c.employee = %(employee)s"
	
	return conditions, filters

def get_columns(filters):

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
			"fieldname": "employee_number",
			"label": _("Emp No"),
			"fieldtype": "Data",
			"width": 100
		}
	]
	
	columns += [
		{
			"fieldname": "total_normal_hours_float",
			"label": _("Total Normal Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_ot_hours_float",
			"label": _("Total OT Hours"),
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
		}
	]
	
	return columns