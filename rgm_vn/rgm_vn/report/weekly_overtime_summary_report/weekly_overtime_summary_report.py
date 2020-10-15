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
	filters["first_day"] = getdate('{0}-01-01'.format(year))
	filters["last_day"] =  filters.report_date	
	
	conditions, filters = get_conditions(filters)

	#get range week
	filters["month_first_day"] = getdate('{0}-{1}-01'.format(year, month))
	filters["month_last_day"] = filters.report_date

	week_no = 0
	first_day_of_week = get_first_day_of_week(filters["month_first_day"])

	filters["week"] = {}
	while first_day_of_week <= filters.report_date:
		filters["week"][week_no] = {}
		filters["week"][week_no]["week_first_day"] = first_day_of_week
		filters["week"][week_no]["week_last_day"] = add_days(filters["week"][week_no]["week_first_day"], 6)
		if filters["week"][week_no]["week_last_day"] > filters.report_date:
			filters["week"][week_no]["week_last_day"] = filters.report_date
		first_day_of_week = add_days(filters["week"][week_no]["week_last_day"], 1)
		week_no += 1
		
	columns = get_columns(filters)
	data = get_checkins(conditions, filters)
	data = get_result_as_list(data, filters)

	result = []
	data_sum = frappe._dict()
	for d in data:
		c_date = d["c_date"].strftime("%y-%m-%d")
		c_day =  d["c_date"].strftime("%a")
		c_d = d["c_date"].strftime("%d")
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
			data_sum[key]["total_month_ot_hours_float"] = 0		
			for i in range(len(filters["week"])):
				data_sum[key]["week_{0}".format(i)] = 0
		
		
		data_sum[key]["total_ot1_hours_float"] += d.ot1_hours_float
		data_sum[key]["total_ot2_hours_float"] += d.ot2_hours_float
		data_sum[key]["total_sun_ot1_hours_float"] += d.sun_ot1_hours_float
		data_sum[key]["total_sun_ot2_hours_float"] += d.sun_ot2_hours_float
		
		data_sum[key]["total_normal_hours_float"] += d.normal_hours_float
		data_sum[key]["total_ot_hours_float"] += d.ot1_hours_float + d.ot2_hours_float + d.sun_ot1_hours_float + d.sun_ot2_hours_float
		data_sum[key]["total_total_hours_float"] += d.total_hours_float

		for i in range(len(filters["week"])):
			_week_first_day = filters["week"][i]["week_first_day"]
			_week_last_day = filters["week"][i]["week_last_day"]
			if d["c_date"] >= _week_first_day and d["c_date"] <= _week_last_day:
				data_sum[key]["week_{0}".format(i)] += d.ot1_hours_float + d.ot2_hours_float + d.sun_ot1_hours_float + d.sun_ot2_hours_float
		
		if d["c_date"] >= filters["month_first_day"] and d["c_date"] <= filters["month_last_day"]:
			data_sum[key]["total_month_ot_hours_float"] += d.ot1_hours_float + d.ot2_hours_float + d.sun_ot1_hours_float + d.sun_ot2_hours_float

	for employee in data_sum:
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
		},
	]
	for i in range(len(filters["week"])):
		col_week = '{0}'.format(filters["week"][i]["week_first_day"])
		col = {
			"fieldname": 'week_{0}'.format(i),
			"label": '{0} -> {1}'.format(filters["week"][i]["week_first_day"].strftime("%m-%d"), filters["week"][i]["week_last_day"].strftime("%m-%d")),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		}
		columns.append(col)
	
	columns += [
		# {
		# 	"fieldname": "total_normal_hours_float",
		# 	"label": _("Total Normal Hours"),
		# 	"fieldtype": "Float",
		# 	"precision": 2,
		# 	"width": 140
		# },
		{
			"fieldname": "total_month_ot_hours_float",
			"label": _("Month OT Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},
		{
			"fieldname": "total_ot_hours_float",
			"label": _("Year OT Hours"),
			"fieldtype": "Float",
			"precision": 2,
			"width": 140
		},		
		# {
		# 	"fieldname": "total_total_hours_float",
		# 	"label": _("Total Working Hours"),
		# 	"precision": 2,
		# 	"fieldtype": "Float",
		# 	"width": 140
		# },
		# {
		# 	"fieldname": "total_ot1_hours_float",
		# 	"label": _("Total OT1 Hours"),
		# 	"fieldtype": "Float",
		# 	"precision": 2,
		# 	"width": 140
		# },
		# {
		# 	"fieldname": "total_ot2_hours_float",
		# 	"label": _("Total OT2 Hours"),
		# 	"fieldtype": "Float",
		# 	"precision": 2,
		# 	"width": 140
		# },
		# {
		# 	"fieldname": "total_sun_ot1_hours_float",
		# 	"label": _("Total Sun OT1 Hours"),
		# 	"fieldtype": "Float",
		# 	"precision": 2,
		# 	"width": 140
		# },
		# {
		# 	"fieldname": "total_sun_ot2_hours_float",
		# 	"label": _("Total Sun OT2 Hours"),
		# 	"fieldtype": "Float",
		# 	"precision": 2,
		# 	"width": 140
		# }
	]
	
	return columns