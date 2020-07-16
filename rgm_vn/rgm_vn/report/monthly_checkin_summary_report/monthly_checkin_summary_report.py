# Copyright (c) 2013, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt, cint
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months,\
	formatdate, to_timedelta, cstr, time_diff, time_diff_in_hours, rounded
import math
from rgm_vn.rgm_vn.report.monthly_checkin_detail_report.monthly_checkin_detail_report import get_result_as_list, get_checkins, get_conditions
from calendar import monthrange

def execute(filters=None):
	if not filters: filters = {}
	
	conditions, filters = get_conditions(filters)

	filters["total_days_in_month"] = monthrange(cint(filters.year), filters.month)[1]
	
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
		
		if c_day != "Sun":
			data_sum[key][c_d_nc] = d.normal_hours_float
			data_sum[key][c_d_tc] = d.ot1_hours_float
			data_sum[key][c_d_ca3] = d.ot2_hours_float
		else:
			data_sum[key][c_d_nc] = d.normal_hours_float
			data_sum[key][c_d_tc] = d.sun_ot1_hours_float
			data_sum[key][c_d_ca3] = d.sun_ot2_hours_float
		
		data_sum[key]["total_normal_hours_float"] += d.normal_hours_float
		data_sum[key]["total_ot1_hours_float"] += d.ot1_hours_float
		data_sum[key]["total_ot2_hours_float"] += d.ot2_hours_float
		data_sum[key]["total_sun_ot1_hours_float"] += d.sun_ot1_hours_float
		data_sum[key]["total_sun_ot2_hours_float"] += d.sun_ot2_hours_float
		data_sum[key]["total_total_hours_float"] += d.total_hours_float


	for employee in data_sum:
		result.append(data_sum[employee])

	return columns, result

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
	
	for day in range(filters["total_days_in_month"]):
		col_day = '{:02d}'.format(day+1)
		for total in ["NC","TC","CA3"]:
			col = {
				"fieldname": col_day+"_"+total,
				"label": col_day+" "+total,
				"fieldtype": "Data",
				"width": 70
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
	
	return columns