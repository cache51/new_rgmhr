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

def execute(filters=None):
	if not filters: filters = {}

	conditions, filters = get_conditions(filters)

	filters["total_days_in_month"] = monthrange(cint(filters.year), filters.month)[1]
	list_leave_type = frappe.get_list('Leave Type', filters={'name': ['LIKE','%RDN']}, fields=['name', 'leave_type_short_name'], order_by="weightage")

	# get settings
	checkin_settings = frappe.get_doc("Checkin Settings", filters.company)
	settings_default = get_settings(filters, checkin_settings)
	
	settings_days = frappe._dict()
	for checkin_settings_day in checkin_settings.days:
		settings_days[checkin_settings_day.from_date] = get_settings(filters, checkin_settings_day)
	
	off_days = [d.off_date for d in checkin_settings.off_days]
	
	columns = get_columns(filters, list_leave_type)

	data = get_checkins(conditions, filters)
	data = get_result_as_list(data, filters)

	from_date = filters.first_day
	to_date = filters.last_day
	
	#filter by employee
	condition_employee = ""
	if filters.get("employee"): 
		condition_employee = """ and e.employee = "{}" """.format(filters.get("employee"))
		
	#get list Support Hours
	list_support = frappe.db.sql("""SELECT e.employee, e.posting_date, SUM(e.normal_hours) as total_support_normal_hours,
			SUM(e.ot1_hours) as total_support_ot1_hours , SUM(e.ot2_hours) as total_support_ot2_hours
		FROM `tabEmployee Support Hours` e
		WHERE e.posting_date >= %(first_day)s AND e.posting_date <= %(last_day)s {condition_employee}
		GROUP BY e.employee
	""".format(condition_employee=condition_employee), {
		"first_day" : filters.first_day,
		"last_day" : filters.last_day,
	}, as_dict=1, debug=0)

	supports = frappe._dict()
	for d in list_support:
		supports[d.employee] = frappe._dict({
			"total_support_normal_hours": d.total_support_normal_hours,
			"total_support_ot1_hours": d.total_support_ot1_hours,
			"total_support_ot2_hours": d.total_support_ot2_hours
		})
	
	#get list Non Deduct Attendance Allowance
	list_non_deduct_attendance = frappe.db.sql("""SELECT e.employee, e.posting_date, SUM(e.normal_hours) as total_normal_hours,
			SUM(e.ot1_hours) as total_ot1_hours , SUM(e.ot2_hours) as total_ot2_hours
		FROM `tabNon Deduct Attendance Allowance` e
		WHERE e.posting_date >= %(first_day)s AND e.posting_date <= %(last_day)s {condition_employee}
		GROUP BY e.employee
	""".format(condition_employee=condition_employee), {
		"first_day" : filters.first_day,
		"last_day" : filters.last_day,
	}, as_dict=1, debug=0)

	non_deduct_attendances = frappe._dict()
	for d in list_non_deduct_attendance:
		non_deduct_attendances[d.employee] = frappe._dict({
			"total_non_deduct_attendance_normal_hours": d.total_normal_hours,
			"total_non_deduct_attendance_ot1_hours": d.total_ot1_hours,
			"total_non_deduct_attendance_ot2_hours": d.total_ot2_hours
		})
	
	#get holidays
	holidays = []
	holiday_list = None
	
	if filters.company == "RGM DaNang":
		holiday_list = "{0} VN Holidays".format(filters.year)
	elif data:			
		holiday_list = get_holiday_list_for_employee(data[0]["employee"])

	if holiday_list:
		holidays = [d.holiday_date for d in frappe.db.sql("""select holiday_date from `tabHoliday` h1, `tabHoliday List` h2
			where h1.parent = h2.name and h1.holiday_date between %s and %s
			and h2.name = %s""", (from_date, to_date, holiday_list), as_dict=1, debug=0)]

	#get total_full_normal_hours_float
	total_full_normal_hours_float = 0
	total_full_normal_hours_float_old = 0
	total_full_normal_hours_float_pregnant = 0
	for c_date in daterange(from_date,to_date):
		if settings_days.get(c_date):
			settings = settings_days[c_date]
		else:
			settings = settings_default
		if c_date not in off_days:
		# if True:
			c_day = c_date.strftime("%a")
			if c_day == "Sat":
				shift = "saturday"
			elif c_day == "Sun":
				shift = "sunday"
			else:
				shift = "weekday"
			
			total_full_normal_hours_float += settings[shift]["off_hours"]
			total_full_normal_hours_float_old += settings["old_"+shift]["off_hours"]
			total_full_normal_hours_float_pregnant += settings["pregnant_"+shift]["off_hours"]				

	#get list working Hours
	list_working = frappe.db.sql("""SELECT s.employee, s.from_date, s.to_date, s.normal_hours, s.ot1_hours, s.ot2_hours,
			e.employee_name, e.department, e.designation, e.employee_number, e.date_of_joining, e.relieving_date
		FROM `tabEmployee Working Hours` s
		LEFT JOIN `tabEmployee` e ON e.name = s.employee
		WHERE (from_date between %(from_date)s and %(to_date)s
				or to_date between %(from_date)s and %(to_date)s
				or (from_date < %(from_date)s and to_date > %(to_date)s)) {condition_employee}
	""".format(condition_employee=condition_employee), {
		"from_date" : from_date,
		"to_date" : to_date,
	}, as_dict=1, debug=0)

	for d in list_working:
		for c_date in daterange(d.from_date, d.to_date):
			if c_date >= from_date and c_date <= to_date and c_date:
				working = frappe._dict()
				working["employee"] = d.employee
				working["checkin_type"] = "CT"
				working["c_date"] = c_date
				working["employee_name"] = d.employee_name
				working["department"] = d.department
				working["designation"] = d.designation
				working["employee_number"] = d.employee_number
				working["employee_type"] = ""
				working["date_of_joining"] = d.date_of_joining		
				working["relieving_date"] = d.relieving_date
				working["breaks_float"] = 0
				working["pregnant_hours_float"] = 0
				working["short_break_mins_float"] = 0

				working["normal_hours_float"] = d.normal_hours
				working["ot1_hours_float"] = d.ot1_hours
				working["ot2_hours_float"] = d.ot2_hours

				working["total_hours_float"] = working["normal_hours_float"] + working["ot1_hours_float"] + working["ot2_hours_float"]

				c_day = working["c_date"].strftime("%a")
				if c_day == "Sat":
					shift = "saturday"
				elif c_day == "Sun":
					shift = "sunday"
				else:
					shift = "weekday"

				if shift == "sunday": 
					working["sun_ot1_hours_float"] = working["ot1_hours_float"]
					working["sun_ot2_hours_float"] = working["ot2_hours_float"]
					working["ot1_hours_float"] = 0
					working["ot2_hours_float"] = 0
				else:
					working["sun_ot1_hours_float"] = 0
					working["sun_ot2_hours_float"] = 0
				data.append(working)

	
	#get list Leave Application
	list_leave = frappe.db.sql("""SELECT e.employee, e.from_date, e.to_date, e.leave_type, lt.leave_type_short_name
		FROM `tabLeave Application` e
		JOIN `tabLeave Type` lt ON e.leave_type = lt.name
		WHERE e.docstatus=1 and (from_date between %(from_date)s and %(to_date)s
				or to_date between %(from_date)s and %(to_date)s
				or (from_date < %(from_date)s and to_date > %(to_date)s)) {condition_employee}
	""".format(condition_employee=condition_employee), {
		"from_date" : from_date,
		"to_date" : to_date,
	}, as_dict=1, debug=0)

	

	#get list Maternity Leave
	list_ns_leave = frappe.db.sql("""SELECT e.employee, e.ns_from_date as from_date, IFNULL(e.ns_to_date, DATE(%(ns_to_date)s)) as to_date, e.type as employee_type
		FROM `tabEmployee Pregnant` e
		WHERE (ns_from_date between %(ns_from_date)s and %(ns_to_date)s
				or ns_to_date between %(ns_from_date)s and %(ns_to_date)s
				or (ns_from_date < %(ns_from_date)s and ns_to_date > %(ns_to_date)s)) {condition_employee}
	""".format(condition_employee=condition_employee), {
		"ns_from_date" : filters.first_day,
		"ns_to_date" : filters.last_day,
	}, as_dict=1, debug=0)

	leave_type_short_name_ns = "NS"
	leave_type_ns = frappe.get_value("Leave Type", {"leave_type_short_name":leave_type_short_name_ns}, "name") or leave_type_short_name_ns
	leave_type_ns_sat = leave_type_ns + "-"
	leave_type_ns_total_days = leave_type_ns + "_total_days"
	leave_type_ns_total_hours = leave_type_ns + "_total_hours"

	leaves = frappe._dict()

	for d in list_ns_leave:
		for c_date in daterange(d.from_date, d.to_date):
			c_day = c_date.strftime("%a")
			if c_date >= from_date and c_date <= to_date and c_date>=d.from_date and c_date<=d.to_date and c_day != "Sun":
				key = (d.employee, c_date)
				if not leaves.get(key):
					leaves[key] = frappe._dict()
				leaves[key]["employee"] = d.employee
				leaves[key]["c_date"] = c_date
				leaves[key]["from_date"] = d.from_date
				leaves[key]["to_date"] = d.to_date
				leaves[key]["leave_type"] = leave_type_short_name_ns
				leaves[key]["leave_type_short_name"] = leave_type_short_name_ns
				leaves[key]["employee_type"] = d.employee_type

	for d in list_leave:
		for c_date in daterange(d.from_date, d.to_date):
			c_day =  c_date.strftime("%a")
			if c_date >= from_date and c_date <= to_date and c_day!="Sun" and (d.leave_type_short_name =="DS" or c_date not in holidays):
				key = (d.employee, c_date)
				if not leaves.get(key):
					leaves[key] = frappe._dict()
				leaves[key]["employee"] = d.employee
				leaves[key]["c_date"] = c_date
				leaves[key]["from_date"] = d.from_date
				leaves[key]["to_date"] = d.to_date
				leaves[key]["leave_type"] = d.leave_type
				leaves[key]["leave_type_short_name"] = d.leave_type_short_name
	
	result = []
	data_sum = frappe._dict()
	for d in data:
		c_date = d["c_date"]
		c_day =  d["c_date"].strftime("%a")
		c_d = d["c_date"].strftime("%d")
		c_d_nc = c_d + "_" + "N"
		c_d_tc = c_d + "_" + "OT1"
		c_d_ca3 = c_d + "_" + "OT2"
		key =  d["employee"]
		if not data_sum.get(key):
			data_sum[key] = frappe._dict()
					
			data_sum[key]["employee"] = d.employee
			data_sum[key]["employee_name"] = d.employee_name
			data_sum[key]["department"] = d.department
			data_sum[key]["designation"] = d.designation
			data_sum[key]["employee_number"] = d.employee_number
			data_sum[key]["employee_type"] = d.employee_type
			data_sum[key]["date_of_joining"] = d.date_of_joining
			data_sum[key]["relieving_date"] = d.relieving_date
			data_sum[key]["total_normal_hours_float"] = 0
			data_sum[key]["total_ot1_hours_float"] = 0
			data_sum[key]["total_ot2_hours_float"] = 0
			data_sum[key]["total_sun_ot1_hours_float"] = 0
			data_sum[key]["total_sun_ot2_hours_float"] = 0
			data_sum[key]["total_total_hours_float"] = 0
			data_sum[key]["total_breaks_float"] = 0
			data_sum[key]["total_pregnant_hours_float"] = 0	
			data_sum[key]["total_short_break_mins_float"] = 0	
			data_sum[key]["total_short_break_hours_float"] = 0	
			data_sum[key]["total_break_in_out_hours_float"] = 0
				

			data_sum[key]["total_support_normal_hours"] = 0
			data_sum[key]["total_support_ot1_hours"] = 0
			data_sum[key]["total_support_ot2_hours"] = 0

			data_sum[key]["total_non_deduct_attendance_normal_hours"] = 0
			data_sum[key]["total_non_deduct_attendance_ot1_hours"] = 0
			data_sum[key]["total_non_deduct_attendance_ot2_hours"] = 0
			
			data_sum[key]["total_actual_working_days"] = 0

			data_sum[key]["total_working_normal_hours_float"] = 0
			data_sum[key]["total_working_ot1_hours_float"] = 0
			data_sum[key]["total_working_ot2_hours_float"] = 0
			data_sum[key]["total_working_sun_ot1_hours_float"] = 0
			data_sum[key]["total_working_sun_ot2_hours_float"] = 0
			data_sum[key]["total_ct_days"] = 0			

			data_sum[key]["total_create_product_normal_hours"] = 0
			data_sum[key]["total_create_product_ot1_hours"] = 0
			data_sum[key]["total_actual_create_product_ot_hours"] = 0
		
		if d.employee_type:
			data_sum[key]["employee_type"] = d.employee_type
		
		if data_sum[key]["relieving_date"] and c_date >= data_sum[key]["relieving_date"]:
			data_sum[key]["error"] = "@"
		
		if c_day != "Sun":
			if d.get("checkin_type"):
				data_sum[key][c_d_nc] = "{0} ({1})".format(d.normal_hours_float,d["checkin_type"]) 
				data_sum[key][c_d_tc] = "{0} ({1})".format(d.ot1_hours_float,d["checkin_type"])
				data_sum[key][c_d_ca3] = "{0} ({1})".format(d.ot2_hours_float,d["checkin_type"])
			else:
				data_sum[key][c_d_nc] = d.normal_hours_float
				data_sum[key][c_d_tc] = d.ot1_hours_float
				data_sum[key][c_d_ca3] = d.ot2_hours_float
		else:
			if d.get("checkin_type"):
				data_sum[key][c_d_nc] = "{0} ({1})".format(d.normal_hours_float,d["checkin_type"]) 
				data_sum[key][c_d_tc] = "{0} ({1})".format(d.sun_ot1_hours_float,d["checkin_type"])
				data_sum[key][c_d_ca3] = "{0} ({1})".format(d.sun_ot2_hours_float,d["checkin_type"])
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
		data_sum[key]["total_breaks_float"] += d.breaks_float

		if d.get("checkin_type") and d["checkin_type"] == "CT":
			data_sum[key]["total_working_normal_hours_float"] += d.normal_hours_float
			data_sum[key]["total_working_ot1_hours_float"] += d.ot1_hours_float
			data_sum[key]["total_working_ot2_hours_float"] += d.ot2_hours_float
			data_sum[key]["total_working_sun_ot1_hours_float"] += d.sun_ot1_hours_float
			data_sum[key]["total_working_sun_ot2_hours_float"] += d.sun_ot2_hours_float 
			data_sum[key]["total_ct_days"] += 1


		if flt(d.pregnant_hours_float) > 0:
			data_sum[key]["total_pregnant_hours_float"] += d.pregnant_hours_float
		
		if flt(d.short_break_mins_float) > 0:
			data_sum[key]["total_short_break_mins_float"] += d.short_break_mins_float

		data_sum[key]["total_actual_working_days"] += 1

		#support hours
		if supports.get(key) and supports.get(key).get("total_support_normal_hours"):
			data_sum[key]["total_support_normal_hours"] = supports[key]["total_support_normal_hours"]
		if supports.get(key) and supports.get(key).get("total_support_ot1_hours"):
			data_sum[key]["total_support_ot1_hours"] = supports[key]["total_support_ot1_hours"]
		if supports.get(key) and supports.get(key).get("total_support_ot2_hours"):
			data_sum[key]["total_support_ot2_hours"] = supports[key]["total_support_ot2_hours"]
		
		#non_deduct_attendance
		if non_deduct_attendances.get(key) and non_deduct_attendances.get(key).get("total_non_deduct_attendance_normal_hours"):
			data_sum[key]["total_non_deduct_attendance_normal_hours"] = non_deduct_attendances[key]["total_non_deduct_attendance_normal_hours"]
		if non_deduct_attendances.get(key) and non_deduct_attendances.get(key).get("total_non_deduct_attendance_ot1_hours"):
			data_sum[key]["total_non_deduct_attendance_ot1_hours"] = non_deduct_attendances[key]["total_non_deduct_attendance_ot1_hours"]
		if non_deduct_attendances.get(key) and non_deduct_attendances.get(key).get("total_non_deduct_attendance_ot2_hours"):
			data_sum[key]["total_non_deduct_attendance_ot2_hours"] = non_deduct_attendances[key]["total_non_deduct_attendance_ot2_hours"]
		
		if data_sum[key]["total_short_break_mins_float"]:
			data_sum[key]["total_short_break_hours_float"] = truncate(data_sum[key]["total_short_break_mins_float"]/60, 2)
		
		#total actual create product
		data_sum[key]["total_create_product_normal_hours"] = data_sum[key]["total_normal_hours_float"] \
			- data_sum[key]["total_support_normal_hours"] \
			- data_sum[key]["total_short_break_hours_float"]

		data_sum[key]["total_create_product_ot1_hours"] = data_sum[key]["total_ot1_hours_float"] - data_sum[key]["total_support_ot1_hours"]
		data_sum[key]["total_actual_create_product_ot_hours"] = data_sum[key]["total_create_product_normal_hours"] \
			+ data_sum[key]["total_create_product_ot1_hours"] \
			+ data_sum[key]["total_ot2_hours_float"] \
			+ data_sum[key]["total_sun_ot1_hours_float"] \
			+ data_sum[key]["total_sun_ot2_hours_float"]	

	#count leave
	for key_leave in leaves:
		key =  leaves[key_leave]["employee"]
		leave_type_short_name = leaves[key_leave]["leave_type_short_name"]
		c_date = leaves[key_leave]["c_date"]
		c_day =  c_date.strftime("%a")

		if settings_days.get(c_date):
			settings = settings_days[c_date]
		else:
			settings = settings_default

		leave_type_short_name_sat = leave_type_short_name + "-"
		leave_type_short_name_total_days = leave_type_short_name + "_total_days"
		leave_type_short_name_total_hours = leave_type_short_name + "_total_hours"

		# not count holiday
		if leave_type_short_name == "L":
			continue
		# not count off days
		if c_date in off_days:
			continue
		
		if not data_sum.get(key):
			data_sum[key] = frappe._dict()

			e = frappe.get_doc("Employee", key)
			if leaves[key_leave].get("employee_type"):
				employee_type = leaves[key_leave]["employee_type"]
			else:
				employee_type = ""
					
			data_sum[key]["employee"] = e.employee
			data_sum[key]["employee_name"] = e.employee_name
			data_sum[key]["department"] = e.department
			data_sum[key]["designation"] = e.designation
			data_sum[key]["employee_number"] = e.employee_number
			data_sum[key]["employee_type"] = employee_type
			data_sum[key]["date_of_joining"] = e.date_of_joining
			data_sum[key]["relieving_date"] = e.relieving_date
			data_sum[key]["total_normal_hours_float"] = 0
			data_sum[key]["total_ot1_hours_float"] = 0
			data_sum[key]["total_ot2_hours_float"] = 0
			data_sum[key]["total_sun_ot1_hours_float"] = 0
			data_sum[key]["total_sun_ot2_hours_float"] = 0
			data_sum[key]["total_total_hours_float"] = 0
			data_sum[key]["total_breaks_float"] = 0
			data_sum[key]["total_pregnant_hours_float"] = 0	
			data_sum[key]["total_short_break_mins_float"] = 0	
			data_sum[key]["total_short_break_hours_float"] = 0	
				

			data_sum[key]["total_support_normal_hours"] = 0
			data_sum[key]["total_support_ot1_hours"] = 0
			data_sum[key]["total_support_ot2_hours"] = 0

			data_sum[key]["total_non_deduct_attendance_normal_hours"] = 0
			data_sum[key]["total_non_deduct_attendance_ot1_hours"] = 0
			data_sum[key]["total_non_deduct_attendance_ot2_hours"] = 0
			
			data_sum[key]["total_actual_working_days"] = 0

			data_sum[key]["total_create_product_normal_hours"] = 0
			data_sum[key]["total_create_product_ot1_hours"] = 0
			data_sum[key]["total_actual_create_product_ot_hours"] = 0

		if not data_sum.get(key).get(leave_type_short_name):
			data_sum[key][leave_type_short_name] = 0

		if not data_sum.get(key).get(leave_type_short_name_sat):
			data_sum[key][leave_type_short_name_sat] = 0
		
		if not data_sum.get(key).get(leave_type_short_name_total_days):
			data_sum[key][leave_type_short_name_total_days] = 0
		
		if not data_sum.get(key).get(leave_type_short_name_total_hours):
			data_sum[key][leave_type_short_name_total_hours] = 0
		
		if not data_sum.get(key).get("all_leave_total_hours"):
			data_sum[key]["all_leave_total_hours"] = 0

		data_sum[key][leave_type_short_name_total_days] +=1

		c_d = c_date.strftime("%d")
		c_d_nc = c_d + "_" + "N"

		if data_sum[key].get(c_d_nc):
			data_sum[key][c_d_nc] = "{0} ({1})".format(data_sum[key][c_d_nc],leave_type_short_name)
			data_sum[key]["error"] = "@"
		else:
			data_sum[key][c_d_nc] = leave_type_short_name
		
		if c_day == "Sat":
			shift = "saturday"
		elif c_day == "Sun":
			shift = "sunday"
		else:
			shift = "weekday"
		
		if data_sum[key]["employee_type"] == "Old":
			data_sum[key][leave_type_short_name_total_hours] += settings["old_"+shift]["off_hours"]
			data_sum[key]["all_leave_total_hours"] += settings["old_"+shift]["off_hours"]
		elif data_sum[key]["employee_type"] == "Pregnant"  or data_sum[key]["employee_type"] == "Baby":
			data_sum[key][leave_type_short_name_total_hours] += settings["pregnant_"+shift]["off_hours"]
			data_sum[key]["all_leave_total_hours"] += settings["pregnant_"+shift]["off_hours"]
		else:
			data_sum[key][leave_type_short_name_total_hours] += settings[shift]["off_hours"]
			data_sum[key]["all_leave_total_hours"] += settings[shift]["off_hours"]

		if shift == "saturday":
			data_sum[key][leave_type_short_name_sat] +=1
		else:
			data_sum[key][leave_type_short_name] +=1
			
	
	#holidays
	leave_type_holiday = "L"
	leave_type_holiday_sat = leave_type_holiday + "-"
	leave_type_holiday_total_days = leave_type_holiday + "_total_days"
	leave_type_holiday_total_hours = leave_type_holiday + "_total_hours"

	for c_date in holidays:
		for employee in data_sum:	
			
			key =  employee
			c_day =  c_date.strftime("%a")
			
			#validate holiday < date_of_joining
			if data_sum[key]["date_of_joining"] and c_date < data_sum[key]["date_of_joining"]:
				continue
			
			if data_sum[key]["relieving_date"] and c_date >= data_sum[key]["relieving_date"]:
				continue
			
			#validate holiday not in NS and DS
			key_leave = (employee, getdate(c_date))
			if leaves.get(key_leave) and leaves[key_leave]["leave_type_short_name"] == "NS":
				continue
			if leaves.get(key_leave) and leaves[key_leave]["leave_type_short_name"] == "DS":
				continue

			if c_day != "Sun":
				if not data_sum.get(key):
					data_sum[key] = frappe._dict()

				if not data_sum.get(key).get(leave_type_holiday):
					data_sum[key][leave_type_holiday] = 0

				if not data_sum.get(key).get(leave_type_holiday_sat):
					data_sum[key][leave_type_holiday_sat] = 0
				
				if not data_sum.get(key).get(leave_type_holiday_total_days):
					data_sum[key][leave_type_holiday_total_days] = 0
				
				if not data_sum.get(key).get(leave_type_holiday_total_hours):
					data_sum[key][leave_type_holiday_total_hours] = 0

				if not data_sum.get(key).get("all_leave_total_hours"):
					data_sum[key]["all_leave_total_hours"] = 0

				data_sum[key][leave_type_holiday_total_days] +=1

				c_d = c_date.strftime("%d")
				c_d_nc = c_d + "_" + "N"

				if data_sum[key].get(c_d_nc):
					data_sum[key][c_d_nc] = "{0} ({1})".format(data_sum[key][c_d_nc],leave_type_holiday)
					data_sum[key]["error"] = "@"
				else:
					data_sum[key][c_d_nc] = leave_type_holiday
				
				if c_day == "Sat":
					 shift= "saturday"
				elif c_day == "Sun":
					shift = "sunday"
				else:
					shift = "weekday"

				if data_sum[key]["employee_type"] == "Old":
					data_sum[key][leave_type_holiday_total_hours] += settings["old_"+shift]["off_hours"]
					data_sum[key]["all_leave_total_hours"] += settings["old_"+shift]["off_hours"]
				elif data_sum[key]["employee_type"] == "Pregnant" or data_sum[key]["employee_type"] == "Baby":
					data_sum[key][leave_type_holiday_total_hours] += settings["pregnant_"+shift]["off_hours"]
					data_sum[key]["all_leave_total_hours"] += settings["pregnant_"+shift]["off_hours"]
				else:
					data_sum[key][leave_type_holiday_total_hours] += settings[shift]["off_hours"]
					data_sum[key]["all_leave_total_hours"] += settings[shift]["off_hours"]	

				if shift == "saturday":
					data_sum[key][leave_type_holiday_sat] +=1
				else:
					data_sum[key][leave_type_holiday] +=1

	for employee in data_sum:
		for leave_type in list_leave_type:
			#set default = 0
			_leave_type = leave_type.leave_type_short_name
			_leave_type_sat = _leave_type + "-"
			_leave_type_total_days = _leave_type + "_total_days"
			_leave_type_total_hours = _leave_type + "_total_hours"

			if not data_sum.get(employee).get(_leave_type):
				data_sum[employee][_leave_type] = 0

			if not data_sum.get(employee).get(_leave_type_sat):
				data_sum[employee][_leave_type_sat] = 0
			
			if not data_sum.get(employee).get(_leave_type_total_days):
				data_sum[employee][_leave_type_total_days] = 0
			
			if not data_sum.get(employee).get(_leave_type_total_hours):
				data_sum[employee][_leave_type_total_hours] = 0
			
			if not data_sum.get(employee).get("all_leave_total_hours"):
				data_sum[employee]["all_leave_total_hours"] = 0
			
			if not data_sum.get(employee).get("total_normal_hours_float"):
				data_sum[employee]["total_normal_hours_float"] = 0
			
			if not data_sum.get(employee).get("total_break_in_out_hours_float"):
				data_sum[employee]["total_break_in_out_hours_float"] = 0
		
		if data_sum[employee]["employee_type"] == "Old":
			data_sum[employee]["total_break_in_out_hours_float"] = total_full_normal_hours_float_old \
				- data_sum[employee]["total_normal_hours_float"] \
				- data_sum[employee]["all_leave_total_hours"]
		elif data_sum[employee]["employee_type"] == "Pregnant" or data_sum[employee]["employee_type"] == "Baby":
			data_sum[employee]["total_break_in_out_hours_float"] = total_full_normal_hours_float_pregnant \
				- data_sum[employee]["total_normal_hours_float"] \
				- data_sum[employee]["all_leave_total_hours"] \
				- data_sum[employee]["total_pregnant_hours_float"]
		else:
			data_sum[employee]["total_break_in_out_hours_float"] = total_full_normal_hours_float \
				- data_sum[employee]["total_normal_hours_float"] \
				- data_sum[employee]["all_leave_total_hours"]
		
		#Non Deduct Attendance Allowance
		data_sum[employee]["total_break_in_out_hours_float"] -= data_sum[employee]["total_non_deduct_attendance_normal_hours"]

		data_sum[employee]["total_breaks_float"] = truncate(data_sum[employee]["total_breaks_float"], 2)
		data_sum[employee]["total_short_break_hours_float"] = truncate(data_sum[employee]["total_short_break_hours_float"], 2)
		data_sum[employee]["total_break_in_out_hours_float"] = truncate(data_sum[employee]["total_break_in_out_hours_float"], 2)
		data_sum[employee]["total_create_product_normal_hours"] = truncate(data_sum[employee]["total_create_product_normal_hours"], 2)
		data_sum[employee]["total_create_product_ot1_hours"] = truncate(data_sum[employee]["total_create_product_ot1_hours"], 2)
		data_sum[employee]["total_actual_create_product_ot_hours"] = truncate(data_sum[employee]["total_actual_create_product_ot_hours"], 2)
		

		result.append(data_sum[employee])

	return columns, result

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