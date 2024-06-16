# Copyright (c) 2013, vinhnguyen.t090@gmail.com and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.utils import flt
from frappe import msgprint, _
from frappe.utils import get_first_day, get_last_day, add_to_date, nowdate, getdate, add_days, add_months,\
	formatdate, to_timedelta, cstr, time_diff, time_diff_in_hours, rounded, cint
import math
from datetime import timedelta
from rgm_vn.utils.employee import get_list_old

def execute(filters=None):
	if not filters: filters = {}
	
	conditions, filters = get_conditions(filters)
	columns = get_columns()

	data = get_checkins(conditions, filters)
	data = get_result_as_list(data, filters)

	return columns, data

def get_checkin_settings(checkin_settings, c_date=None, department=None):

	#TODO Temp For RGM Da Nang
	if checkin_settings.get(department):
		if checkin_settings["default"]["company"] == "RGM DaNang":
			if c_date and c_date < getdate("2021-12-31"):
				department = None

	settings = checkin_settings["default"]

	if not checkin_settings.get(department):
		if checkin_settings["default"]["days"].get(c_date):
			settings = checkin_settings["default"]["days"][c_date]
		else:
			settings = checkin_settings["default"]
	else:
		if checkin_settings[department]["days"].get(c_date):
			settings = checkin_settings[department]["days"][c_date]
		else:
			settings = checkin_settings[department]

	if not settings.get("name"):
		settings = checkin_settings["default"]
		
	return settings

def get_settings(filters, checkin_settings):

	settings_weekday = None
	settings_saturday = None
	settings_sunday = None
	settings_pregnant_weekday = None
	settings_pregnant_saturday = None
	settings_pregnant_sunday = None
	settings_baby_weekday = None
	settings_baby_saturday = None
	settings_baby_sunday = None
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
	if checkin_settings.baby_weekday:
		settings_baby_weekday = frappe.get_doc("Checkin Shift Type", checkin_settings.baby_weekday)
	if checkin_settings.baby_saturday:
		settings_baby_saturday = frappe.get_doc("Checkin Shift Type", checkin_settings.baby_saturday)
	if checkin_settings.baby_sunday:
		settings_baby_sunday = frappe.get_doc("Checkin Shift Type", checkin_settings.baby_sunday)
	if checkin_settings.old_weekday:
		settings_old_weekday = frappe.get_doc("Checkin Shift Type", checkin_settings.old_weekday)
	if checkin_settings.old_saturday:
		settings_old_saturday = frappe.get_doc("Checkin Shift Type", checkin_settings.old_saturday)
	if checkin_settings.old_sunday:
		settings_old_sunday = frappe.get_doc("Checkin Shift Type", checkin_settings.old_sunday)

	settings = frappe._dict()

	settings["name"] = checkin_settings.name
	settings["company"] = filters.company

	for shift in [
		"weekday", "saturday", "sunday", 
		"pregnant_weekday", "pregnant_saturday", "pregnant_sunday", 
		"baby_weekday", "baby_saturday", "baby_sunday", 
		"old_weekday", "old_saturday", "old_sunday"]:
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
		elif shift == "baby_weekday":
			settings_shift = settings_baby_weekday
		elif shift == "baby_saturday":
			settings_shift = settings_baby_saturday
		elif shift == "baby_sunday":
			settings_shift = settings_baby_sunday
		elif shift == "old_weekday":
			settings_shift = settings_old_weekday
		elif shift == "old_saturday":
			settings_shift = settings_old_saturday
		elif shift == "old_sunday":
			settings_shift = settings_old_sunday
		
		if settings_shift:
			settings[shift]["morning_duty_in_enable"] = settings_shift.morning_duty_in_enable
			settings[shift]["lunch_out_enable"] = settings_shift.lunch_out_enable
			settings[shift]["lunch_in_enable"] = settings_shift.lunch_in_enable
			settings[shift]["evening_duty_out_enable"] = settings_shift.evening_duty_out_enable
			settings[shift]["ot_enable"] = settings_shift.ot_enable
			settings[shift]["off_hours"] = settings_shift.off_hours
			
			#morning_duty_in
			settings[shift]["morning_duty_in"] = to_timedelta(settings_shift.morning_duty_in)
			settings[shift]["morning_duty_in_from"] = to_timedelta(settings_shift.morning_duty_in_from)
			settings[shift]["morning_duty_in_to"] = to_timedelta(settings_shift.morning_duty_in_to)
			settings[shift]["morning_duty_in_round_from"] = to_timedelta(settings_shift.morning_duty_in_round_from)
			settings[shift]["morning_duty_in_round_to"] = to_timedelta(settings_shift.morning_duty_in_round_to)

			settings[shift]["morning_duty_in_display"] = to_timedelta(settings_shift.morning_duty_in_display)
			settings[shift]["morning_duty_in_display_from"] = to_timedelta(settings_shift.morning_duty_in_display_from)
			settings[shift]["morning_duty_in_display_to"] = to_timedelta(settings_shift.morning_duty_in_display_to)

			#morning_duty_in #float
			settings[shift]["morning_duty_in_float"] = settings[shift]["morning_duty_in"].seconds/(60*60)
			settings[shift]["morning_duty_in_from_float"] = settings[shift]["morning_duty_in_from"].seconds/(60*60)
			settings[shift]["morning_duty_in_to_float"] = settings[shift]["morning_duty_in_to"].seconds/(60*60)
			settings[shift]["morning_duty_in_round_from_float"] = settings[shift]["morning_duty_in_round_from"].seconds/(60*60)
			settings[shift]["morning_duty_in_round_to_float"] = settings[shift]["morning_duty_in_round_to"].seconds/(60*60)

			settings[shift]["morning_duty_in_display_float"] = settings[shift]["morning_duty_in_display"].seconds/(60*60)
			settings[shift]["morning_duty_in_display_from_float"] = settings[shift]["morning_duty_in_display_from"].seconds/(60*60)
			settings[shift]["morning_duty_in_display_to_float"] = settings[shift]["morning_duty_in_display_to"].seconds/(60*60)

			#lunch_out
			settings[shift]["lunch_out"] = to_timedelta(settings_shift.lunch_out)
			settings[shift]["lunch_out_from"] = to_timedelta(settings_shift.lunch_out_from)
			settings[shift]["lunch_out_to"] = to_timedelta(settings_shift.lunch_out_to)
			settings[shift]["lunch_out_round_from"] = to_timedelta(settings_shift.lunch_out_round_from)
			settings[shift]["lunch_out_round_to"] = to_timedelta(settings_shift.lunch_out_round_to)

			settings[shift]["lunch_out_display"] = to_timedelta(settings_shift.lunch_out_display)
			settings[shift]["lunch_out_display_from"] = to_timedelta(settings_shift.lunch_out_display_from)
			settings[shift]["lunch_out_display_to"] = to_timedelta(settings_shift.lunch_out_display_to)

			#lunch_out #float
			settings[shift]["lunch_out_float"] = settings[shift]["lunch_out"].seconds/(60*60)
			settings[shift]["lunch_out_from_float"] = settings[shift]["lunch_out_from"].seconds/(60*60)
			settings[shift]["lunch_out_to_float"] = settings[shift]["lunch_out_to"].seconds/(60*60)
			settings[shift]["lunch_out_round_from_float"] = settings[shift]["lunch_out_round_from"].seconds/(60*60)
			settings[shift]["lunch_out_round_to_float"] = settings[shift]["lunch_out_round_to"].seconds/(60*60)

			settings[shift]["lunch_out_display_float"] = settings[shift]["lunch_out_display"].seconds/(60*60)
			settings[shift]["lunch_out_display_from_float"] = settings[shift]["lunch_out_display_from"].seconds/(60*60)
			settings[shift]["lunch_out_display_to_float"] = settings[shift]["lunch_out_display_to"].seconds/(60*60)

			#lunch_in
			settings[shift]["lunch_in"] = to_timedelta(settings_shift.lunch_in)
			settings[shift]["lunch_in_from"] = to_timedelta(settings_shift.lunch_in_from)
			settings[shift]["lunch_in_to"] = to_timedelta(settings_shift.lunch_in_to)
			settings[shift]["lunch_in_round_from"] = to_timedelta(settings_shift.lunch_in_round_from)
			settings[shift]["lunch_in_round_to"] = to_timedelta(settings_shift.lunch_in_round_to)

			settings[shift]["lunch_in_display"] = to_timedelta(settings_shift.lunch_in_display)
			settings[shift]["lunch_in_display_from"] = to_timedelta(settings_shift.lunch_in_display_from)
			settings[shift]["lunch_in_display_to"] = to_timedelta(settings_shift.morning_duty_in_display_to)

			#lunch_in #float
			settings[shift]["lunch_in_float"] = settings[shift]["lunch_in"].seconds/(60*60)
			settings[shift]["lunch_in_from_float"] = settings[shift]["lunch_in_from"].seconds/(60*60)
			settings[shift]["lunch_in_to_float"] = settings[shift]["lunch_in_to"].seconds/(60*60)
			settings[shift]["lunch_in_round_from_float"] = settings[shift]["lunch_in_round_from"].seconds/(60*60)
			settings[shift]["lunch_in_round_to_float"] = settings[shift]["lunch_in_round_to"].seconds/(60*60)

			settings[shift]["lunch_in_display_float"] = settings[shift]["lunch_in_display"].seconds/(60*60)
			settings[shift]["lunch_in_display_from_float"] = settings[shift]["lunch_in_display_from"].seconds/(60*60)
			settings[shift]["lunch_in_display_to_float"] = settings[shift]["lunch_in_display_to"].seconds/(60*60)

			#evening_duty_out
			settings[shift]["evening_duty_out"] = to_timedelta(settings_shift.evening_duty_out)
			settings[shift]["evening_duty_out_from"] = to_timedelta(settings_shift.evening_duty_out_from)
			settings[shift]["evening_duty_out_to"] = to_timedelta(settings_shift.evening_duty_out_to)
			settings[shift]["evening_duty_out_round_from"] = to_timedelta(settings_shift.evening_duty_out_round_from)
			settings[shift]["evening_duty_out_round_to"] = to_timedelta(settings_shift.evening_duty_out_round_to)

			settings[shift]["evening_duty_out_display"] = to_timedelta(settings_shift.evening_duty_out_display)
			settings[shift]["evening_duty_out_display_from"] = to_timedelta(settings_shift.evening_duty_out_display_from)
			settings[shift]["evening_duty_out_display_to"] = to_timedelta(settings_shift.evening_duty_out_display_to)

			#evening_duty_out #float
			settings[shift]["evening_duty_out_float"] = settings[shift]["evening_duty_out"].seconds/(60*60)
			settings[shift]["evening_duty_out_from_float"] = settings[shift]["evening_duty_out_from"].seconds/(60*60)
			settings[shift]["evening_duty_out_to_float"] = settings[shift]["evening_duty_out_to"].seconds/(60*60)
			settings[shift]["evening_duty_out_round_from_float"] = settings[shift]["evening_duty_out_round_from"].seconds/(60*60)
			settings[shift]["evening_duty_out_round_to_float"] = settings[shift]["evening_duty_out_round_to"].seconds/(60*60)

			settings[shift]["evening_duty_out_display_float"] = settings[shift]["evening_duty_out_display"].seconds/(60*60)
			settings[shift]["evening_duty_out_display_from_float"] = settings[shift]["evening_duty_out_display_from"].seconds/(60*60)
			settings[shift]["evening_duty_out_display_to_float"] = settings[shift]["evening_duty_out_display_to"].seconds/(60*60)

			settings[shift]["ot_from"] = to_timedelta(settings_shift.ot_from)
			settings[shift]["ot_from_float"] = settings[shift]["ot_from"].seconds/(60*60)

			settings[shift]["ot2_from"] = to_timedelta(settings_shift.ot2_from)
			settings[shift]["ot2_to"] = to_timedelta(settings_shift.ot2_to)
			settings[shift]["ot2_from_float"] = settings[shift]["ot2_from"].seconds/(60*60)

			if settings[shift]["ot_enable"] :
				settings[shift]["ot2_to_float"] = 24 + settings[shift]["ot2_to"].seconds/(60*60)
			else:
				if settings[shift]["evening_duty_out_enable"]:
					settings[shift]["ot2_to_float"] = settings[shift]["evening_duty_out_to_float"]
				else:
					settings[shift]["ot2_to_float"] = settings[shift]["morning_duty_in_to_float"]
				
					


			#max float
			settings[shift]["max_morning_float"] = 0
			settings[shift]["max_evening_float"] = 0
			if settings[shift]["morning_duty_in_float"] < settings[shift]["ot_from_float"]:
				settings[shift]["max_morning_float"] = settings[shift]["lunch_out_float"] - settings[shift]["morning_duty_in_float"]

			if settings[shift]["lunch_in_float"] < settings[shift]["ot_from_float"]:
				settings[shift]["max_evening_float"] = settings[shift]["evening_duty_out_float"] - settings[shift]["lunch_in_float"]

			settings[shift]["max_day_float"] = settings[shift]["max_morning_float"] + settings[shift]["max_evening_float"]

			settings[shift]["morning_duty_in_late"] = settings[shift]["morning_duty_in"]
			settings[shift]["morning_duty_in_late_float"] = settings[shift]["morning_duty_in_float"]
			
			if settings[shift]["lunch_in"]:
				settings[shift]["lunch_in_late"] = settings[shift]["lunch_in"] + to_timedelta("00:00:30")
			else:
				settings[shift]["lunch_in_late"] = to_timedelta("00:00:30")
			
			settings[shift]["lunch_in_late_float"] = settings[shift]["lunch_in_late"].seconds/(60*60)
			
			settings[shift]["lunch_out_early"] = settings[shift]["lunch_out"]
			settings[shift]["evening_duty_out_early"] = settings[shift]["evening_duty_out"]

			settings[shift]["lunch_out_early_float"] = settings[shift]["lunch_out_early"].seconds/(60*60)
			settings[shift]["evening_duty_out_early_float"] = settings[shift]["evening_duty_out_early"].seconds/(60*60)
	
	return settings



def get_result_as_list(data, filters, pregnants=None, olds=None):

	#get list Employee Internal Work History
	list_work_history = frappe.db.sql("""SELECT h.parent as employee, h.from_date, COALESCE(h.to_date, %(last_day)s) as to_date, h.designation, h.department
		FROM `tabEmployee Internal Work History` h
		WHERE (h.to_date >= %(first_day)s OR  h.to_date IS NULL) AND h.from_date <= %(last_day)s
		ORDER BY h.parent, h.from_date
	""", {
		"first_day" : filters.first_day,
		"last_day" : filters.last_day,
	}, as_dict=1, debug=0)

	work_historys = frappe._dict()
	for d in list_work_history:
		work_history = frappe._dict({
			"from_date": d.from_date,
			"to_date": d.to_date,
			"designation": d.designation,
			"department": d.department,
		})
		if not work_historys.get(d.employee):
			work_historys[d.employee] = []
		work_historys[d.employee].append(work_history)

	#get list Employee Pregnant
	list_pregnant = frappe.db.sql("""SELECT p.employee, p.from_date, p.to_date, p.type, e.designation
		FROM `tabEmployee Pregnant` p
		JOIN `tabEmployee` e ON e.employee = p.employee
		WHERE p.to_date >= %(first_day)s AND p.from_date <= %(last_day)s
		GROUP BY p.employee
	""", {
		"first_day" : filters.first_day,
		"last_day" : filters.last_day,
	}, as_dict=1, debug=0)

	pregnants = frappe._dict()
	for d in list_pregnant:
		pregnants[d.employee] = frappe._dict({
			"from_date": d.from_date,
			"to_date": d.to_date,
			"type": d.type,
		})
	
	#get list Checkin Baby Designation
	list_baby_designation = []
	baby_designation = frappe.get_doc("VNReference List", {"name":"Checkin Baby Designation", "disabled" : 0})
	if baby_designation:
		list_baby_designation = [ d.reference_name for d in baby_designation.items]

	babies = frappe._dict()
	for d in list_pregnant:
		# if d.type == "Baby" and d.designation in list_baby_designation:
		if d.type == "Baby":
			baby_date = add_days(add_months(d.from_date,12),-1)
			if baby_date > d.to_date:
				baby_date =  d.to_date
			babies[d.employee] = frappe._dict({
				"from_date": d.from_date,
				"baby_date": baby_date,
				"to_date": d.to_date,
				"type": d.type,
			})

	#get list Employee Old
	olds = 	get_list_old(filters.last_day)

	result = []

	key_data = frappe._dict()
	key_list = []

	employees = []
	dates = []

	settings_list = frappe._dict()

	# get settings
	checkin_settings = frappe._dict()
	
	# get setting default
	_checkin_settings = frappe.get_doc("Checkin Settings", {"company":filters.company, "is_default":1})
	checkin_settings["default"] = get_settings(filters, _checkin_settings)

	checkin_settings["default"]["days"] = frappe._dict()
	for d in _checkin_settings.days:
		checkin_settings["default"]["days"][d.from_date] = get_settings(filters, d)
	
	#get list settings by Checkin Settings by Department
	settings_departments_list = frappe.get_all("Checkin Settings by Department", {"company":filters.company}, ["department", "checkin_settings"])
	for d in settings_departments_list:
		_checkin_settings = frappe.get_doc("Checkin Settings", d.checkin_settings)
		checkin_settings[d.department] = get_settings(filters, _checkin_settings)
		checkin_settings[d.department]["days"] = frappe._dict()
		for settings_day in _checkin_settings.days:
			checkin_settings[d.department]["days"][settings_day.from_date] = get_settings(filters, settings_day)

	for d in data:
		c_name = d.c_name
		checkin_type = d.checkin_type
		c_time = to_timedelta(d.c_time)
		c_date = d.c_date
		employee = d.employee

		c_time_float = c_time.seconds/(60*60)

		c_day =  c_date.strftime("%a")
		if c_day == "Sat":
			shift = "saturday"
		elif c_day == "Sun":
			shift = "sunday"
		else:
			shift = "weekday"
		
		department, designation = get_department_designation(employee, d.department, d.designation, c_date, work_historys)
		# department = d.department
		# if work_historys.get(employee):
		# 	for work_history in work_historys[employee]:
		# 		if c_date >= getdate(work_history["from_date"]) and (not work_history["to_date"] or c_date <= getdate(work_history["to_date"])):
		# 			department = work_history["department"]
		
		# Check employee type
		is_pregnant = False
		if pregnants.get(employee):
			if c_date >= pregnants[employee]["from_date"] and c_date <= pregnants[employee]["to_date"]:
				is_pregnant = True
			
		is_baby = False
		if babies.get(employee) and designation in list_baby_designation:
			if c_date >= babies[employee]["from_date"] and c_date <= babies[employee]["baby_date"]:
				is_baby = True
		
		is_old = False
		if olds.get(employee):
			if c_date >= olds[employee]["from_date"]:
				is_old = True

		if is_baby:
			shift = "baby_" + shift
		elif is_pregnant:
			shift = "pregnant_" + shift
		elif is_old:
			shift = "old_" + shift
		
		
			
		settings = get_checkin_settings(checkin_settings, c_date, department)

		if not settings_list.get((employee, c_date)):
			settings_list[(employee,c_date)] = settings

		ot2_to = settings[shift]["ot2_to"]

		#Overwrite date OT2
		if (c_time <= ot2_to):
			c_date = add_days(c_date, -1)
			c_time_float = 24 + c_time_float

		if (c_date < filters.get("first_day")):
			continue
		if (c_date > filters.get("last_day")):
			continue

		key = (employee, c_date)

		if employee not in employees:
			employees.append(employee)
		
		if c_date not in dates:
			dates.append(c_date)
		
		c_day =  c_date.strftime("%a")

		if c_day == "Sat":
			shift = "saturday"
		elif c_day == "Sun":
			shift = "sunday"
		else:
			shift = "weekday"
		
		if is_baby:
			shift = "baby_" + shift
		elif is_pregnant:
			shift = "pregnant_" + shift
		elif is_old:
			shift = "old_" + shift

		#morning_duty_in
		morning_duty_in = settings[shift]["morning_duty_in"]
		morning_duty_in_from = settings[shift]["morning_duty_in_from"]
		morning_duty_in_to = settings[shift]["morning_duty_in_to"]
		morning_duty_in_round_from = settings[shift]["morning_duty_in_round_from"]
		morning_duty_in_round_to = settings[shift]["morning_duty_in_round_to"]

		morning_duty_in_display = settings[shift]["morning_duty_in_display"]
		morning_duty_in_display_from = settings[shift]["morning_duty_in_display_from"]
		morning_duty_in_display_to = settings[shift]["morning_duty_in_display_to"]

		#morning_duty_in #float
		morning_duty_in_float = settings[shift]["morning_duty_in_float"]
		morning_duty_in_from_float = settings[shift]["morning_duty_in_from_float"]
		morning_duty_in_to_float = settings[shift]["morning_duty_in_to_float"]
		morning_duty_in_round_from_float = settings[shift]["morning_duty_in_round_from_float"]
		morning_duty_in_round_to_float = settings[shift]["morning_duty_in_round_to_float"]

		morning_duty_in_display_float = settings[shift]["morning_duty_in_display_float"]
		morning_duty_in_display_from_float = settings[shift]["morning_duty_in_display_from_float"]
		morning_duty_in_display_to_float = settings[shift]["morning_duty_in_display_to_float"]

		#lunch_out
		lunch_out = settings[shift]["lunch_out"]
		lunch_out_from = settings[shift]["lunch_out_from"]
		lunch_out_to = settings[shift]["lunch_out_to"]
		lunch_out_round_from = settings[shift]["lunch_out_round_from"]
		lunch_out_round_to = settings[shift]["lunch_out_round_to"]

		lunch_out_display = settings[shift]["lunch_out_display"]
		lunch_out_display_from = settings[shift]["lunch_out_display_from"]
		lunch_out_display_to = settings[shift]["lunch_out_display_to"]

		#lunch_out #float
		lunch_out_float = settings[shift]["lunch_out_float"]
		lunch_out_from_float = settings[shift]["lunch_out_from_float"]
		lunch_out_to_float = settings[shift]["lunch_out_to_float"]
		lunch_out_round_from_float = settings[shift]["lunch_out_round_from_float"]
		lunch_out_round_to_float = settings[shift]["lunch_out_round_to_float"]

		lunch_out_display_float = settings[shift]["lunch_out_display_float"]
		lunch_out_display_from_float = settings[shift]["lunch_out_display_from_float"]
		lunch_out_display_to_float = settings[shift]["lunch_out_display_to_float"]

		#lunch_in
		lunch_in = settings[shift]["lunch_in"]
		lunch_in_from = settings[shift]["lunch_in_from"]
		lunch_in_to = settings[shift]["lunch_in_to"]
		lunch_in_round_from = settings[shift]["lunch_in_round_from"]
		lunch_in_round_to = settings[shift]["lunch_in_round_to"]

		lunch_in_display = settings[shift]["lunch_in_display"]
		lunch_in_display_from = settings[shift]["lunch_in_display_from"]
		lunch_in_display_to = settings[shift]["lunch_in_display_to"]

		#lunch_in #float
		lunch_in_float = settings[shift]["lunch_in_float"]
		lunch_in_from_float = settings[shift]["lunch_in_from_float"]
		lunch_in_to_float = settings[shift]["lunch_in_to_float"]
		lunch_in_round_from_float = settings[shift]["lunch_in_round_from_float"]
		lunch_in_round_to_float = settings[shift]["lunch_in_round_to_float"]

		lunch_in_display_float = settings[shift]["lunch_in_display_float"]
		lunch_in_display_from_float = settings[shift]["lunch_in_display_from_float"]
		lunch_in_display_to_float = settings[shift]["lunch_in_display_to_float"]

		#evening_duty_out
		evening_duty_out = settings[shift]["evening_duty_out"]
		evening_duty_out_from = settings[shift]["evening_duty_out_from"]
		evening_duty_out_to = settings[shift]["evening_duty_out_to"]
		evening_duty_out_round_from = settings[shift]["evening_duty_out_round_from"]
		evening_duty_out_round_to = settings[shift]["evening_duty_out_round_to"]

		evening_duty_out_display = settings[shift]["evening_duty_out_display"]
		evening_duty_out_display_from = settings[shift]["evening_duty_out_display_from"]
		evening_duty_out_display_to = settings[shift]["evening_duty_out_display_to"]

		#evening_duty_out #float
		evening_duty_out_float = settings[shift]["evening_duty_out_float"]
		evening_duty_out_from_float = settings[shift]["evening_duty_out_from_float"]
		evening_duty_out_to_float = settings[shift]["evening_duty_out_to_float"]
		evening_duty_out_round_from_float = settings[shift]["evening_duty_out_round_from_float"]
		evening_duty_out_round_to_float = settings[shift]["evening_duty_out_round_to_float"]

		evening_duty_out_display_float = settings[shift]["evening_duty_out_display_float"]
		evening_duty_out_display_from_float = settings[shift]["evening_duty_out_display_from_float"]
		evening_duty_out_display_to_float = settings[shift]["evening_duty_out_display_to_float"]

		max_morning_float = settings[shift]["max_morning_float"]
		max_evening_float = settings[shift]["max_evening_float"]
		max_day_float = settings[shift]["max_day_float"]				

		morning_duty_in_late = settings[shift]["morning_duty_in_late"]
		lunch_in_late = settings[shift]["lunch_in_late"]
		lunch_out_early = settings[shift]["lunch_out_early"]
		evening_duty_out_early = settings[shift]["evening_duty_out_early"]

		morning_duty_in_late_float = settings[shift]["morning_duty_in_late_float"]
		lunch_in_late_float = settings[shift]["lunch_in_late_float"]
		lunch_out_early_float = settings[shift]["lunch_out_early_float"]
		evening_duty_out_early_float = settings[shift]["evening_duty_out_early_float"]

		ot_from = settings[shift]["ot_from"]
		ot_from_float = settings[shift]["ot_from_float"]
		ot2_to_float = settings[shift]["ot2_to_float"]
		ot2_from_float = settings[shift]["ot2_from_float"]	
		

		if not key_data.get(key):
			
			key_data[key] = frappe._dict()
			key_data[key]["employee"] = d.employee
			key_data[key]["employee_name"] = d.employee_name
			key_data[key]["department"] = department
			key_data[key]["designation"] = d.designation			
			key_data[key]["employee_number"] = d.employee_number
			key_data[key]["employee_type"] = ""
			key_data[key]["date_of_joining"] = d.date_of_joining
			key_data[key]["relieving_date"] = d.relieving_date
			key_data[key]["c_date"] = c_date
			key_data[key]["c_time"] = c_time
			key_data[key]["c_time_float"] = c_time_float
			key_data[key]["duty_in_name"] = "--------"
			key_data[key]["lunch_out_name"] = "--------"
			key_data[key]["lunch_in_name"] = "--------"
			key_data[key]["duty_out_name"] = "--------"
			key_data[key]["break_out_1_name"] = "--------"
			key_data[key]["break_in_1_name"] = "--------"
			key_data[key]["break_out_2_name"] = "--------"
			key_data[key]["break_in_2_name"] = "--------"
		
		
		
		if is_baby:
			key_data[key]["employee_type"] = babies[employee]["type"]
		elif is_pregnant:
			key_data[key]["employee_type"] = pregnants[employee]["type"]
		elif is_old:
			key_data[key]["employee_type"] = "Old"

		# c_time = to_timedelta(d.c_time)

		if not key_data[key].get("all_checkin_data"):
			key_data[key]["all_checkin_data"] = {}
		
		key_data[key]["all_checkin_data"][cstr(d.c_time)] = d
		key_data[key]["all_checkin_data"][cstr(d.c_time)]["c_date"] = c_date
		key_data[key]["all_checkin_data"][cstr(d.c_time)]["c_time_float"] = c_time_float

		if not key_data[key].get("all_checkin"):
			key_data[key]["all_checkin"] = []

		key_data[key]["all_checkin"].append(cstr(d.c_time))
		
		if settings[shift]["morning_duty_in_enable"] and (checkin_type == "Duty In" or (c_time_float >= morning_duty_in_from_float and c_time_float <= morning_duty_in_to_float and not key_data[key].get("duty_in") and not checkin_type)):
			key_data[key]["duty_in_name"] = c_name
			key_data[key]["duty_in"] = c_time
			key_data[key]["duty_in_float"] = c_time_float
		
		if settings[shift]["lunch_out_enable"] and (checkin_type == "Lunch Out" or (c_time_float >= lunch_out_from_float and c_time_float <= lunch_out_to_float  and not checkin_type)):
			key_data[key]["lunch_out_name"] = c_name
			key_data[key]["lunch_out"] = c_time
			key_data[key]["lunch_out_float"] = c_time_float
		
		if settings[shift]["lunch_in_enable"] and (checkin_type == "Lunch In" or (c_time_float >= lunch_in_from_float and c_time_float <= lunch_in_to_float and not key_data[key].get("lunch_in") and not checkin_type)):
			key_data[key]["lunch_in_name"] = c_name
			key_data[key]["lunch_in"] = c_time
			key_data[key]["lunch_in_float"] = c_time_float

		if  settings[shift]["evening_duty_out_enable"] and (checkin_type == "Duty Out" or (c_time_float >= evening_duty_out_from_float and c_time_float <= ot2_to_float and not checkin_type)):
			key_data[key]["duty_out_name"] = c_name
			key_data[key]["duty_out"] = c_time
			key_data[key]["duty_out_float"] = c_time_float
		
		if checkin_type == "Break Out 1":
			key_data[key]["break_out_1_name"] = c_name
			key_data[key]["break_out_1"] = c_time
			key_data[key]["break_out_1_float"] = c_time_float
		
		if checkin_type == "Break In 1":
			key_data[key]["break_in_1_name"] = c_name
			key_data[key]["break_in_1"] = c_time
			key_data[key]["break_in_1_float"] = c_time_float
		
		if checkin_type == "Break Out 2":
			key_data[key]["break_out_2_name"] = c_name
			key_data[key]["break_out_2"] = c_time
			key_data[key]["break_out_2_float"] = c_time_float
		
		if checkin_type == "Break In 2":
			key_data[key]["break_in_2_name"] = c_name
			key_data[key]["break_in_2"] = c_time
			key_data[key]["break_in_2_float"] = c_time_float
		

	# sort date
	dates.sort()
	
	#check case have only 2 punch
	for employee in employees:
		for c_date in dates:
			key = (employee, c_date)

			c_day =  c_date.strftime("%a")
			if c_day == "Sat":
				shift = "saturday"
			elif c_day == "Sun":
				shift = "sunday"
			else:
				shift = "weekday"

			department, designation = get_department_designation(employee, key_data[key]["department"],  key_data[key]["designation"], c_date, work_historys)
			
			# Check employee type
			is_pregnant = False
			if pregnants.get(employee):
				if c_date >= pregnants[employee]["from_date"] and c_date <= pregnants[employee]["to_date"]:
					is_pregnant = True
			
			is_baby = False
			if babies.get(employee) and designation in list_baby_designation:
				if c_date >= babies[employee]["from_date"] and c_date <= babies[employee]["baby_date"]:
					is_baby = True
			
			is_old = False
			if olds.get(employee):
				if c_date >= olds[employee]["from_date"]:
					is_old = True
			
			if is_baby:
				shift = "baby_" + shift
			elif is_pregnant:
				shift = "pregnant_" + shift
			elif is_old:
				shift = "old_" + shift

			if settings_list.get((employee, c_date)):
				settings = settings_list[(employee, c_date)]
			else:
				continue

			#morning_duty_in
			morning_duty_in = settings[shift]["morning_duty_in"]
			morning_duty_in_from = settings[shift]["morning_duty_in_from"]
			morning_duty_in_to = settings[shift]["morning_duty_in_to"]
			morning_duty_in_round_from = settings[shift]["morning_duty_in_round_from"]
			morning_duty_in_round_to = settings[shift]["morning_duty_in_round_to"]

			morning_duty_in_display = settings[shift]["morning_duty_in_display"]
			morning_duty_in_display_from = settings[shift]["morning_duty_in_display_from"]
			morning_duty_in_display_to = settings[shift]["morning_duty_in_display_to"]

			#morning_duty_in #float
			morning_duty_in_float = settings[shift]["morning_duty_in_float"]
			morning_duty_in_from_float = settings[shift]["morning_duty_in_from_float"]
			morning_duty_in_to_float = settings[shift]["morning_duty_in_to_float"]
			morning_duty_in_round_from_float = settings[shift]["morning_duty_in_round_from_float"]
			morning_duty_in_round_to_float = settings[shift]["morning_duty_in_round_to_float"]

			morning_duty_in_display_float = settings[shift]["morning_duty_in_display_float"]
			morning_duty_in_display_from_float = settings[shift]["morning_duty_in_display_from_float"]
			morning_duty_in_display_to_float = settings[shift]["morning_duty_in_display_to_float"]

			#lunch_out
			lunch_out = settings[shift]["lunch_out"]
			lunch_out_from = settings[shift]["lunch_out_from"]
			lunch_out_to = settings[shift]["lunch_out_to"]
			lunch_out_round_from = settings[shift]["lunch_out_round_from"]
			lunch_out_round_to = settings[shift]["lunch_out_round_to"]

			lunch_out_display = settings[shift]["lunch_out_display"]
			lunch_out_display_from = settings[shift]["lunch_out_display_from"]
			lunch_out_display_to = settings[shift]["lunch_out_display_to"]

			#lunch_out #float
			lunch_out_float = settings[shift]["lunch_out_float"]
			lunch_out_from_float = settings[shift]["lunch_out_from_float"]
			lunch_out_to_float = settings[shift]["lunch_out_to_float"]
			lunch_out_round_from_float = settings[shift]["lunch_out_round_from_float"]
			lunch_out_round_to_float = settings[shift]["lunch_out_round_to_float"]

			lunch_out_display_float = settings[shift]["lunch_out_display_float"]
			lunch_out_display_from_float = settings[shift]["lunch_out_display_from_float"]
			lunch_out_display_to_float = settings[shift]["lunch_out_display_to_float"]

			#lunch_in
			lunch_in = settings[shift]["lunch_in"]
			lunch_in_from = settings[shift]["lunch_in_from"]
			lunch_in_to = settings[shift]["lunch_in_to"]
			lunch_in_round_from = settings[shift]["lunch_in_round_from"]
			lunch_in_round_to = settings[shift]["lunch_in_round_to"]

			lunch_in_display = settings[shift]["lunch_in_display"]
			lunch_in_display_from = settings[shift]["lunch_in_display_from"]
			lunch_in_display_to = settings[shift]["lunch_in_display_to"]

			#lunch_in #float
			lunch_in_float = settings[shift]["lunch_in_float"]
			lunch_in_from_float = settings[shift]["lunch_in_from_float"]
			lunch_in_to_float = settings[shift]["lunch_in_to_float"]
			lunch_in_round_from_float = settings[shift]["lunch_in_round_from_float"]
			lunch_in_round_to_float = settings[shift]["lunch_in_round_to_float"]

			lunch_in_display_float = settings[shift]["lunch_in_display_float"]
			lunch_in_display_from_float = settings[shift]["lunch_in_display_from_float"]
			lunch_in_display_to_float = settings[shift]["lunch_in_display_to_float"]

			#evening_duty_out
			evening_duty_out = settings[shift]["evening_duty_out"]
			evening_duty_out_from = settings[shift]["evening_duty_out_from"]
			evening_duty_out_to = settings[shift]["evening_duty_out_to"]
			evening_duty_out_round_from = settings[shift]["evening_duty_out_round_from"]
			evening_duty_out_round_to = settings[shift]["evening_duty_out_round_to"]

			evening_duty_out_display = settings[shift]["evening_duty_out_display"]
			evening_duty_out_display_from = settings[shift]["evening_duty_out_display_from"]
			evening_duty_out_display_to = settings[shift]["evening_duty_out_display_to"]

			#evening_duty_out #float
			evening_duty_out_float = settings[shift]["evening_duty_out_float"]
			evening_duty_out_from_float = settings[shift]["evening_duty_out_from_float"]
			evening_duty_out_to_float = settings[shift]["evening_duty_out_to_float"]
			evening_duty_out_round_from_float = settings[shift]["evening_duty_out_round_from_float"]
			evening_duty_out_round_to_float = settings[shift]["evening_duty_out_round_to_float"]

			evening_duty_out_display_float = settings[shift]["evening_duty_out_display_float"]
			evening_duty_out_display_from_float = settings[shift]["evening_duty_out_display_from_float"]
			evening_duty_out_display_to_float = settings[shift]["evening_duty_out_display_to_float"]

			max_morning_float = settings[shift]["max_morning_float"]
			max_evening_float = settings[shift]["max_evening_float"]
			max_day_float = settings[shift]["max_day_float"]				

			morning_duty_in_late = settings[shift]["morning_duty_in_late"]
			lunch_in_late = settings[shift]["lunch_in_late"]
			lunch_out_early = settings[shift]["lunch_out_early"]
			evening_duty_out_early = settings[shift]["evening_duty_out_early"]

			morning_duty_in_late_float = settings[shift]["morning_duty_in_late_float"]
			lunch_in_late_float = settings[shift]["lunch_in_late_float"]
			lunch_out_early_float = settings[shift]["lunch_out_early_float"]
			evening_duty_out_early_float = settings[shift]["evening_duty_out_early_float"]

			ot_from = settings[shift]["ot_from"]
			ot_from_float = settings[shift]["ot_from_float"]
			ot2_to_float = settings[shift]["ot2_to_float"]
			ot2_from_float = settings[shift]["ot2_from_float"]		

			if key_data.get(key):
				#check case have only 2 punch c1
				if key_data[key].get("duty_in") and not key_data[key].get("lunch_out"):
					for c_time in key_data[key]["all_checkin"]:
						d = key_data[key]["all_checkin_data"][c_time]
						c_time_float = d.c_time_float

						if c_time_float >= morning_duty_in_from_float and c_time_float <= morning_duty_in_to_float:
							if not key_data[key].get("lunch_out_float") and d.c_name != key_data[key]["duty_in_name"] and not d.checkin_type and (c_time_float - key_data[key].get("duty_in_float") > 0.083):
								key_data[key]["lunch_out_name"] = d.c_name
								key_data[key]["lunch_out"] = d.c_time
								key_data[key]["lunch_out_float"] = d.c_time_float

							if key_data[key].get("lunch_out_float") and c_time_float > key_data[key].get("lunch_out_float") and d.c_name != key_data[key]["duty_in_name"] and not d.checkin_type and c_time_float > key_data[key].get("duty_in_float"):
								key_data[key]["lunch_out_name"] = d.c_name
								key_data[key]["lunch_out"] = d.c_time
								key_data[key]["lunch_out_float"] = d.c_time_float

				#check case have only 2 punch c2
				if key_data[key].get("duty_out") and not key_data[key].get("lunch_in"):
					for c_time in key_data[key]["all_checkin"]:
						d = key_data[key]["all_checkin_data"][c_time]
						c_time_float = d.c_time_float

						if c_time_float >= evening_duty_out_from_float and c_time_float <= evening_duty_out_to_float:
							if not key_data[key].get("lunch_in_float") and d.c_name != key_data[key]["duty_out_name"]  and not d.checkin_type and (key_data[key].get("duty_out_float") - c_time_float > 0.083):
								key_data[key]["lunch_in_name"] = d.c_name
								key_data[key]["lunch_in"] = d.c_time
								key_data[key]["lunch_in_float"] = d.c_time_float
							
							if key_data[key].get("lunch_in_float") and c_time_float < key_data[key].get("lunch_in_float") and d.c_name != key_data[key]["duty_out_name"]  and not d.checkin_type:
								key_data[key]["lunch_in_name"] = d.c_name
								key_data[key]["lunch_in"] = d.c_time
								key_data[key]["lunch_in_float"] = d.c_time_float
				
				#check case have only 2 punch c2
				if key_data[key].get("lunch_in") and not key_data[key].get("duty_out"):
					for c_time in key_data[key]["all_checkin"]:
						d = key_data[key]["all_checkin_data"][c_time]
						c_time_float = d.c_time_float

						if c_time_float >= lunch_in_from_float and c_time_float <= lunch_in_to_float:
							if not key_data[key].get("duty_out_float") and d.c_name != key_data[key]["lunch_in_name"]  and not d.checkin_type and (c_time_float - key_data[key].get("lunch_in_float") > 0.083):
								key_data[key]["duty_out_name"] = d.c_name
								key_data[key]["duty_out"] = d.c_time
								key_data[key]["duty_out_float"] = d.c_time_float
							
							if key_data[key].get("duty_out_float") and c_time_float > key_data[key].get("lunch_in_float") and d.c_name != key_data[key]["lunch_in_name"]  and not d.checkin_type:
								key_data[key]["duty_out_name"] = d.c_name
								key_data[key]["duty_out"] = d.c_time
								key_data[key]["duty_out_float"] = d.c_time_float
				
				# Disable auto input if not same range
				# if key_data[key].get("duty_in") and key_data[key].get("duty_out") and not key_data[key].get("lunch_out") and not key_data[key].get("lunch_in"):
				# 	key_data[key]["lunch_out"] = lunch_out
				# 	key_data[key]["lunch_in"] = lunch_in
				
				#auto set break
				len_checkin_duty_in = 0
				len_checkin_duty_out = 0
				c_time_float_old = 0
				for c_time in key_data[key]["all_checkin"]:
					d = key_data[key]["all_checkin_data"][c_time]
					c_time_float = d.c_time_float					
					if c_time_float - c_time_float_old > 0.083:
						if c_time_float >= morning_duty_in_from_float and c_time_float <= lunch_out_float and d.c_name != key_data[key]["duty_in_name"] and d.c_name != key_data[key]["lunch_out_name"]:
							if  key_data[key].get("duty_in_float") and key_data[key].get("lunch_out_float") and c_time_float - key_data[key]["duty_in_float"] > 0.083 and key_data[key]["lunch_out_float"] - c_time_float >  0.083:
								len_checkin_duty_in += 1
						if c_time_float >= evening_duty_out_from_float and c_time_float <= evening_duty_out_to_float and d.c_name != key_data[key]["lunch_in_name"] and d.c_name != key_data[key]["duty_out_name"]:
							if key_data[key].get("lunch_in_float") and key_data[key].get("duty_out_float") and c_time_float - key_data[key]["lunch_in_float"] > 0.083 and key_data[key]["duty_out_float"] - c_time_float >  0.083:
								len_checkin_duty_out += 1
					c_time_float_old = c_time_float
				
				if (len_checkin_duty_in != 2 and len_checkin_duty_in != 0) and key_data[key].get("duty_in"):
					key_data[key]["error"] = "@"
				if (len_checkin_duty_out != 2 and len_checkin_duty_out != 0) and key_data[key].get("duty_out"):
					key_data[key]["error"] = "@"
				
				if len_checkin_duty_in == 2 and key_data[key].get("duty_in"):
					for c_time in key_data[key]["all_checkin"]:
						d = key_data[key]["all_checkin_data"][c_time]
						c_time_float = d.c_time_float

						if c_time_float >= morning_duty_in_from_float and c_time_float <= lunch_out_float \
							and d.c_name != key_data[key]["duty_in_name"] and d.c_name != key_data[key]["lunch_out_name"] and not d.checkin_type:

							if not key_data[key].get("break_out_1") :
								key_data[key]["break_out_1_name"] = d.c_name
								key_data[key]["break_out_1"] = d.c_time
								key_data[key]["break_out_1_float"] = d.c_time_float

							if key_data[key].get("break_out_1") and c_time_float < key_data[key].get("break_out_1_float"):
								key_data[key]["break_out_1_name"] = d.c_name
								key_data[key]["break_out_1"] = d.c_time
								key_data[key]["break_out_1_float"] = d.c_time_float
							
							if not key_data[key].get("break_in_1"):
								key_data[key]["break_in_1_name"] = d.c_name
								key_data[key]["break_in_1"] = d.c_time
								key_data[key]["break_in_1_float"] = d.c_time_float

							if key_data[key].get("break_in_1") and c_time_float > key_data[key].get("break_in_1_float"):
								key_data[key]["break_in_1_name"] = d.c_name
								key_data[key]["break_in_1"] = d.c_time
								key_data[key]["break_in_1_float"] = d.c_time_float
				
				#auto set break2
				if len_checkin_duty_out == 2 and key_data[key].get("duty_out"):
					for c_time in key_data[key]["all_checkin"]:
						d = key_data[key]["all_checkin_data"][c_time]
						c_time_float = d.c_time_float
						if c_time_float >= evening_duty_out_from_float and c_time_float <= evening_duty_out_to_float \
							and d.c_name != key_data[key]["duty_out_name"] and d.c_name != key_data[key]["lunch_in_name"] and not d.checkin_type:
							if not key_data[key].get("break_out_2"):
								key_data[key]["break_out_2_name"] = d.c_name
								key_data[key]["break_out_2"] = d.c_time
								key_data[key]["break_out_2_float"] = d.c_time_float

							if key_data[key].get("break_out_2") and c_time_float < key_data[key].get("break_out_2_float"):
								key_data[key]["break_out_2_name"] = d.c_name
								key_data[key]["break_out_2"] = d.c_time
								key_data[key]["break_out_2_float"] = d.c_time_float
							
							if not key_data[key].get("break_in_2")  and not d.checkin_type:
								key_data[key]["break_in_2_name"] = d.c_name
								key_data[key]["break_in_2"] = d.c_time
								key_data[key]["break_in_2_float"] = d.c_time_float

							if key_data[key].get("break_in_2") and c_time_float > key_data[key].get("break_in_2_float"):
								key_data[key]["break_in_2_name"] = d.c_name
								key_data[key]["break_in_2"] = d.c_time
								key_data[key]["break_in_2_float"] = d.c_time_float

	for employee in employees:
		for c_date in dates:

			key = (employee, c_date)
			if key_data.get(key):

				error = ""

				# if c_date.strftime("%a") == "Sat":
				# 	if not (key_data[key].get("duty_in") and key_data[key].get("lunch_out")):
				# 		error = "@"
				# else:
				# 	if not (key_data[key].get("duty_in") and key_data[key].get("lunch_out") and key_data[key].get("lunch_in") and key_data[key].get("duty_out")):
				# 		error = "@"

				key_data[key]["c_day"] =  c_date.strftime("%a")

				if key_data[key]["c_day"] == "Sat":
					shift = "saturday"
				elif key_data[key]["c_day"] == "Sun":
					shift = "sunday"
				else:
					shift = "weekday"
				
				

				department, designation = get_department_designation(employee, key_data[key]["department"], key_data[key]["designation"], c_date, work_historys)

				# Check employee type
				is_pregnant = False
				if pregnants.get(employee):
					if c_date >= pregnants[employee]["from_date"] and c_date <= pregnants[employee]["to_date"]:
						is_pregnant = True

				is_baby = False
				if babies.get(employee) and designation in list_baby_designation:
					if c_date >= babies[employee]["from_date"] and c_date <= babies[employee]["baby_date"]:
						is_baby = True

				is_old = False
				if olds.get(employee):
					if c_date >= olds[employee]["from_date"]:
						is_old = True
				
				if is_baby:
					shift = "baby_" + shift
				elif is_pregnant:
					shift = "pregnant_" + shift
				elif is_old:
					shift = "old_" + shift
				
				if settings_list.get((employee, c_date)):
					settings = settings_list[(employee, c_date)]
				else:
					continue

				#morning_duty_in
				morning_duty_in = settings[shift]["morning_duty_in"]
				morning_duty_in_from = settings[shift]["morning_duty_in_from"]
				morning_duty_in_to = settings[shift]["morning_duty_in_to"]
				morning_duty_in_round_from = settings[shift]["morning_duty_in_round_from"]
				morning_duty_in_round_to = settings[shift]["morning_duty_in_round_to"]

				morning_duty_in_display = settings[shift]["morning_duty_in_display"]
				morning_duty_in_display_from = settings[shift]["morning_duty_in_display_from"]
				morning_duty_in_display_to = settings[shift]["morning_duty_in_display_to"]

				#morning_duty_in #float
				morning_duty_in_float = settings[shift]["morning_duty_in_float"]
				morning_duty_in_from_float = settings[shift]["morning_duty_in_from_float"]
				morning_duty_in_to_float = settings[shift]["morning_duty_in_to_float"]
				morning_duty_in_round_from_float = settings[shift]["morning_duty_in_round_from_float"]
				morning_duty_in_round_to_float = settings[shift]["morning_duty_in_round_to_float"]

				morning_duty_in_display_float = settings[shift]["morning_duty_in_display_float"]
				morning_duty_in_display_from_float = settings[shift]["morning_duty_in_display_from_float"]
				morning_duty_in_display_to_float = settings[shift]["morning_duty_in_display_to_float"]

				#lunch_out
				lunch_out = settings[shift]["lunch_out"]
				lunch_out_from = settings[shift]["lunch_out_from"]
				lunch_out_to = settings[shift]["lunch_out_to"]
				lunch_out_round_from = settings[shift]["lunch_out_round_from"]
				lunch_out_round_to = settings[shift]["lunch_out_round_to"]

				lunch_out_display = settings[shift]["lunch_out_display"]
				lunch_out_display_from = settings[shift]["lunch_out_display_from"]
				lunch_out_display_to = settings[shift]["lunch_out_display_to"]

				#lunch_out #float
				lunch_out_float = settings[shift]["lunch_out_float"]
				lunch_out_from_float = settings[shift]["lunch_out_from_float"]
				lunch_out_to_float = settings[shift]["lunch_out_to_float"]
				lunch_out_round_from_float = settings[shift]["lunch_out_round_from_float"]
				lunch_out_round_to_float = settings[shift]["lunch_out_round_to_float"]

				lunch_out_display_float = settings[shift]["lunch_out_display_float"]
				lunch_out_display_from_float = settings[shift]["lunch_out_display_from_float"]
				lunch_out_display_to_float = settings[shift]["lunch_out_display_to_float"]

				#lunch_in
				lunch_in = settings[shift]["lunch_in"]
				lunch_in_from = settings[shift]["lunch_in_from"]
				lunch_in_to = settings[shift]["lunch_in_to"]
				lunch_in_round_from = settings[shift]["lunch_in_round_from"]
				lunch_in_round_to = settings[shift]["lunch_in_round_to"]

				lunch_in_display = settings[shift]["lunch_in_display"]
				lunch_in_display_from = settings[shift]["lunch_in_display_from"]
				lunch_in_display_to = settings[shift]["lunch_in_display_to"]

				#lunch_in #float
				lunch_in_float = settings[shift]["lunch_in_float"]
				lunch_in_from_float = settings[shift]["lunch_in_from_float"]
				lunch_in_to_float = settings[shift]["lunch_in_to_float"]
				lunch_in_round_from_float = settings[shift]["lunch_in_round_from_float"]
				lunch_in_round_to_float = settings[shift]["lunch_in_round_to_float"]

				lunch_in_display_float = settings[shift]["lunch_in_display_float"]
				lunch_in_display_from_float = settings[shift]["lunch_in_display_from_float"]
				lunch_in_display_to_float = settings[shift]["lunch_in_display_to_float"]

				#evening_duty_out
				evening_duty_out = settings[shift]["evening_duty_out"]
				evening_duty_out_from = settings[shift]["evening_duty_out_from"]
				evening_duty_out_to = settings[shift]["evening_duty_out_to"]
				evening_duty_out_round_from = settings[shift]["evening_duty_out_round_from"]
				evening_duty_out_round_to = settings[shift]["evening_duty_out_round_to"]

				evening_duty_out_display = settings[shift]["evening_duty_out_display"]
				evening_duty_out_display_from = settings[shift]["evening_duty_out_display_from"]
				evening_duty_out_display_to = settings[shift]["evening_duty_out_display_to"]

				#evening_duty_out #float
				evening_duty_out_float = settings[shift]["evening_duty_out_float"]
				evening_duty_out_from_float = settings[shift]["evening_duty_out_from_float"]
				evening_duty_out_to_float = settings[shift]["evening_duty_out_to_float"]
				evening_duty_out_round_from_float = settings[shift]["evening_duty_out_round_from_float"]
				evening_duty_out_round_to_float = settings[shift]["evening_duty_out_round_to_float"]

				evening_duty_out_display_float = settings[shift]["evening_duty_out_display_float"]
				evening_duty_out_display_from_float = settings[shift]["evening_duty_out_display_from_float"]
				evening_duty_out_display_to_float = settings[shift]["evening_duty_out_display_to_float"]

				max_morning_float = settings[shift]["max_morning_float"]
				max_evening_float = settings[shift]["max_evening_float"]
				max_day_float = settings[shift]["max_day_float"]				

				morning_duty_in_late = settings[shift]["morning_duty_in_late"]
				lunch_in_late = settings[shift]["lunch_in_late"]
				lunch_out_early = settings[shift]["lunch_out_early"]
				evening_duty_out_early = settings[shift]["evening_duty_out_early"]

				morning_duty_in_late_float = settings[shift]["morning_duty_in_late_float"]
				lunch_in_late_float = settings[shift]["lunch_in_late_float"]
				lunch_out_early_float = settings[shift]["lunch_out_early_float"]
				evening_duty_out_early_float = settings[shift]["evening_duty_out_early_float"]

				ot_from = settings[shift]["ot_from"]
				ot_from_float = settings[shift]["ot_from_float"]
				ot2_to_float = settings[shift]["ot2_to_float"]
				ot2_from_float = settings[shift]["ot2_from_float"]	
				

				key_data[key]["morning"] = 0
				key_data[key]["lunch"] = 0
				key_data[key]["break_1"] = 0
				key_data[key]["break_2"] = 0
				key_data[key]["break_ot1"] = 0
				key_data[key]["break_ot2"] = 0
				key_data[key]["evening"] = 0
				key_data[key]["full_duty"] = 0
				key_data[key]["ot1"] = 0
				key_data[key]["ot2"] = 0
				key_data[key]["ot_hours"] = 0

				key_data[key]["late_in"] = ""
				key_data[key]["early_out"] = ""
				key_data[key]["error"] = key_data[key]["error"] if key_data[key].get("error") else ""

				#Set error
				if key_data[key].get("duty_in_float"):
					if key_data[key].get("duty_in_float") > morning_duty_in_late_float:
						key_data[key]["late_in"] = "Late In"
				
				if key_data[key].get("lunch_in_float"):
					if key_data[key].get("lunch_in_float") > lunch_in_late_float:
						key_data[key]["late_in"] = "Late In"
				
				if key_data[key].get("duty_out_float"):
					if key_data[key].get("duty_out_float") < evening_duty_out_early_float:
						key_data[key]["early_out"] = "Early Out"
				
				if key_data[key].get("lunch_out_float"):
					if key_data[key].get("lunch_out_float") < lunch_out_early_float:
						key_data[key]["early_out"] = "Early Out"

				
				row_show = True;

				if filters.get("grace_period"):
					if filters.get("grace_period") == "Late or Early":
						if key_data[key]["late_in"] or key_data[key]["early_out"]:
							row_show = True;
						else:
							row_show = False;
					elif (filters.get("grace_period") == key_data[key]["late_in"] or filters.get("grace_period") ==  key_data[key]["early_out"]):
						row_show = True;
					else:
						row_show = False;
					
				if row_show == True:
					# Round time
					if key_data[key].get("duty_in"):
						if key_data[key]["duty_in_float"] >= morning_duty_in_round_from_float and key_data[key]["duty_in_float"] <= morning_duty_in_round_to_float:
							key_data[key]["duty_in"] = morning_duty_in
							key_data[key]["duty_in_float"] = morning_duty_in_float

					if key_data[key].get("lunch_out_float"):
						if key_data[key]["lunch_out_float"] >= lunch_out_round_from_float and key_data[key]["lunch_out_float"] <= lunch_out_round_to_float:
							key_data[key]["lunch_out"] = lunch_out
							key_data[key]["lunch_out_float"] = lunch_out_float
							
					if key_data[key].get("lunch_in"):
						if key_data[key]["lunch_in_float"] >= lunch_in_round_from_float and key_data[key]["lunch_in_float"] <= lunch_in_round_to_float:
							key_data[key]["lunch_in"] = lunch_in
							key_data[key]["lunch_in_float"] = lunch_in_float

					if key_data[key].get("duty_out_float"):
						if key_data[key]["duty_out_float"] >= evening_duty_out_round_from_float and key_data[key]["duty_out_float"] <= evening_duty_out_round_to_float:
							key_data[key]["duty_out"] = evening_duty_out
							key_data[key]["duty_out_float"] = evening_duty_out_float
					
					# Validate lunch_out. lunch_out > duty_in
					if key_data[key].get("duty_in") and key_data[key].get("lunch_out") and key_data[key].get("lunch_out_float") < key_data[key].get("duty_in_float"):
						key_data[key]["lunch_out"] = None
						key_data[key]["lunch_out_float"] = None

					# Validate lunch_in. lunch_in > lunch_out
					if key_data[key].get("lunch_out") and key_data[key].get("lunch_in") and key_data[key].get("lunch_in_float") < key_data[key].get("lunch_out_float"):
						key_data[key]["lunch_in"] = None
						key_data[key]["lunch_in_float"] = None

					# Validate duty_out. duty_out_float > lunch_in_float
					if key_data[key].get("lunch_in_float") and key_data[key].get("duty_out_float") and key_data[key].get("duty_out_float") < key_data[key].get("lunch_in_float"):
						key_data[key]["duty_out"] = None
						key_data[key]["duty_out_float"] = None

					# count hour morning, break_1, lunch, evening, ot1
					if key_data[key].get("lunch_out") and key_data[key].get("duty_in") and key_data[key].get("lunch_out_float") > key_data[key].get("duty_in_float"):
						key_data[key]["morning"] = key_data[key].get("lunch_out_float") - key_data[key].get("duty_in_float")

					if key_data[key].get("break_out_1") and key_data[key].get("break_in_1") and key_data[key].get("break_in_1_float") > key_data[key].get("break_out_1_float"):
						key_data[key]["break_1"] = key_data[key].get("break_in_1_float") - key_data[key].get("break_out_1_float")

					if key_data[key].get("lunch_in") and key_data[key].get("lunch_out") and key_data[key].get("lunch_in_float") > key_data[key].get("lunch_out_float"):
						key_data[key]["lunch"] = key_data[key].get("lunch_in_float") - key_data[key].get("lunch_out_float")
					
					#Count evening, ot1
					if key_data[key].get("duty_out") and key_data[key].get("lunch_in"):
						if ot_from_float > lunch_in_float:
							if key_data[key].get("duty_out_float") > ot_from_float:
								_ot_from_float = ot_from_float
								if key_data[key].get("lunch_in_float") > ot_from_float:
									_ot_from_float = key_data[key].get("lunch_in_float")
								
								_ot2_from_float = ot2_from_float
								if key_data[key].get("lunch_in_float") > ot2_from_float:
									_ot2_from_float = key_data[key].get("lunch_in_float")

								if ot_from_float > key_data[key].get("lunch_in_float"):
									key_data[key]["evening"] = ot_from_float - key_data[key].get("lunch_in_float")
								
								if key_data[key].get("duty_out_float") <= ot2_from_float:
									key_data[key]["ot1"] = key_data[key].get("duty_out_float") - _ot_from_float
								
								if key_data[key].get("duty_out_float") > ot2_from_float:
									key_data[key]["ot1"] = _ot2_from_float - _ot_from_float
									key_data[key]["ot2"] = key_data[key].get("duty_out_float") - _ot2_from_float
									
							else:
								key_data[key]["evening"] = key_data[key].get("duty_out_float") - key_data[key].get("lunch_in_float")
						else:
							_lunch_in_float = key_data[key].get("lunch_in_float")
							# if key_data[key].get("lunch_in_float") > lunch_in_float:
							# 	_lunch_in_float = key_data[key].get("lunch_in_float")

							if key_data[key].get("duty_out_float") <= ot2_from_float:
								key_data[key]["ot1"] = key_data[key].get("duty_out_float") - _lunch_in_float
							
							if key_data[key].get("duty_out_float") > ot2_from_float:
								key_data[key]["ot1"] = ot2_from_float - _lunch_in_float
								key_data[key]["ot2"] = key_data[key].get("duty_out_float") - ot2_from_float
				
					#Count break_2, break_ot1, break_ot2
					if key_data[key].get("break_out_2") and key_data[key].get("break_in_2") \
						and key_data[key].get("break_in_2_float") > key_data[key].get("break_out_2_float"):

						#Count break_2
						if key_data[key].get("break_out_2_float") <= ot_from_float:
							if key_data[key].get("break_in_2_float") <= ot_from_float:
								key_data[key]["break_2"] = key_data[key].get("break_in_2_float") - key_data[key].get("break_out_2_float")
							else:
								key_data[key]["break_2"] = ot_from_float - key_data[key].get("break_out_2_float")
						
						#count break_ot1
						if key_data[key].get("break_out_2_float") <= ot2_from_float and key_data[key].get("break_in_2_float") >= ot_from_float:
							if key_data[key].get("break_out_2_float") <= ot_from_float:
								if key_data[key].get("break_in_2_float") <= ot2_from_float:
									key_data[key]["break_ot1"] = key_data[key].get("break_in_2_float") - ot_from_float
								else:
									key_data[key]["break_ot1"] = ot2_from_float - ot_from_float
							else:
								if key_data[key].get("break_in_2_float") <= ot2_from_float:
									key_data[key]["break_ot1"] = key_data[key].get("break_in_2_float") - key_data[key].get("break_out_2_float")
								else:
									key_data[key]["break_ot1"] = ot2_from_float - key_data[key].get("break_out_2_float")
						
						#count break_ot2
						if key_data[key].get("break_in_2_float") >= ot2_from_float:
							if key_data[key].get("break_out_2_float") >=ot2_from_float:
								key_data[key]["break_ot2"] = key_data[key].get("break_in_2_float") - key_data[key].get("break_out_2_float")
							else:
								key_data[key]["break_ot2"] = key_data[key].get("break_in_2_float") - ot2_from_float
								

					#Set error
					if shift == "weekday" and not (key_data[key]["morning"] and key_data[key]["evening"]):
						key_data[key]["error"] = "Missing Punches"
						
					if key_data[key].get("duty_in") and not key_data[key].get("lunch_out"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("lunch_out") and not key_data[key].get("duty_in"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("lunch_in") and not key_data[key].get("duty_out"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("duty_out") and not key_data[key].get("lunch_in"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("break_out_1") and not key_data[key].get("break_in_1"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("break_in_1") and not key_data[key].get("break_out_1"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("break_out_2") and not key_data[key].get("break_in_2"):
						key_data[key]["error"] = "@"
					elif key_data[key].get("break_in_2") and not key_data[key].get("break_out_2"):
						key_data[key]["error"] = "@"
					
					
					# set full_duty
					if key_data[key].get("morning") and key_data[key].get("evening"):
						key_data[key]["full_duty"] = 1
					elif key_data[key].get("morning") or key_data[key].get("evening"):
						key_data[key]["full_duty"] = 0.5
										
					key_data[key]["total_hours_float"] = 0
					key_data[key]["morning_float"] = 0
					key_data[key]["lunch_float"] = 0
					key_data[key]["break_1_float"] = 0
					key_data[key]["break_2_float"] = 0
					key_data[key]["break_ot1_float"] = 0
					key_data[key]["break_ot2_float"] = 0
					key_data[key]["breaks_float"] = 0					
					key_data[key]["evening_float"] = 0
					key_data[key]["ot1_hours_float"] = 0
					key_data[key]["ot2_hours_float"] = 0
					key_data[key]["sun_ot1_hours_float"] = 0
					key_data[key]["sun_ot2_hours_float"] = 0
					key_data[key]["ot_morning_float"] = 0
					key_data[key]["ot_lunch_float"] = 0
					key_data[key]["ot_evening_float"] = 0					
					key_data[key]["ot1_float"] = 0
					key_data[key]["ot2_float"] = 0
					key_data[key]["normal_hours_float"] = 0
					key_data[key]["pregnant_hours_float"] = ""
					key_data[key]["short_break_mins_float"] = 0
					

					if key_data[key].get("break_1") != 0:
						key_data[key]["break_1_float"] = key_data[key].get("break_1")
					
					if key_data[key].get("break_2") != 0:
						key_data[key]["break_2_float"] = key_data[key].get("break_2")
					
					if key_data[key].get("break_ot1") != 0:
						key_data[key]["break_ot1_float"] = key_data[key].get("break_ot1")
					
					if key_data[key].get("break_ot2") != 0:
						key_data[key]["break_ot2_float"] = key_data[key].get("break_ot2")
					
					key_data[key]["breaks_float"] = key_data[key]["break_1_float"] + key_data[key]["break_2_float"] +  key_data[key]["break_ot1_float"]

					if key_data[key].get("morning") != 0:
						key_data[key]["morning_float"] = key_data[key].get("morning") - key_data[key]["break_1_float"]

						if key_data[key]["morning_float"] > max_morning_float:
							key_data[key]["ot_morning_float"] = key_data[key]["morning_float"] - max_morning_float
							key_data[key]["morning_float"] = max_morning_float
					
					if key_data[key].get("lunch") != 0:
						key_data[key]["lunch_float"] = key_data[key].get("lunch")
					
					if key_data[key].get("evening") != 0:
						key_data[key]["evening_float"] = key_data[key].get("evening") - key_data[key]["break_2_float"]
						#ot_lunch_float
						if key_data[key].get("lunch_in_float") < lunch_in_float:
							key_data[key]["ot_lunch_float"] = lunch_in_float - key_data[key].get("lunch_in_float")
							key_data[key]["evening_float"] = key_data[key]["evening_float"] -  key_data[key]["ot_lunch_float"]
						#ot_evening_float
						if key_data[key]["evening_float"] > max_evening_float:
							key_data[key]["ot_evening_float"] = key_data[key]["evening_float"] - max_evening_float
							key_data[key]["evening_float"] = max_evening_float
					
					if key_data[key].get("ot1") != 0:
						key_data[key]["ot1_float"] = key_data[key].get("ot1") - key_data[key]["break_ot1_float"]
						#ot_evening_float
						if key_data[key]["evening_float"] > max_evening_float:
							key_data[key]["ot1_float"] += (key_data[key]["evening_float"] - max_evening_float)
							key_data[key]["evening_float"] = max_evening_float
					
					if key_data[key].get("ot2") != 0:
						key_data[key]["ot2_float"] = key_data[key].get("ot2") - key_data[key]["break_ot2_float"]
					
					key_data[key]["ot1_hours_float"] = key_data[key]["ot_morning_float"] + key_data[key]["ot_lunch_float"] + key_data[key]["ot_evening_float"] + key_data[key]["ot1_float"]
					key_data[key]["ot2_hours_float"] = key_data[key]["ot2_float"]
					key_data[key]["normal_hours_float"] = key_data[key]["morning_float"] + key_data[key]["evening_float"]
					
					key_data[key]["total_hours_float"] = key_data[key]["normal_hours_float"] + key_data[key]["ot1_hours_float"] + key_data[key]["ot2_hours_float"]

					if shift == "sunday":
						key_data[key]["sun_ot1_hours_float"] = key_data[key]["ot1_hours_float"]
						key_data[key]["sun_ot2_hours_float"] = key_data[key]["ot2_hours_float"]
						key_data[key]["ot1_hours_float"] = 0
						key_data[key]["ot2_hours_float"] = 0

					
					key_data[key]["all_checkin"] = " || ".join(key_data[key]["all_checkin"])
					key_data[key]["morning"] = key_data[key].get("morning") or ""
					key_data[key]["lunch"] = key_data[key].get("lunch") or ""
					key_data[key]["evening"] = key_data[key].get("evening") or ""

					key_data[key]["total_hours_float"] = key_data[key].get("total_hours_float") if (key_data[key].get("total_hours_float") > 0) else ""
					key_data[key]["full_duty"] = key_data[key].get("full_duty") or ""
					key_data[key]["ot_hours"] = key_data[key].get("ot_hours") or ""

					e_department = key_data[key]["department"]
					e_designation = key_data[key]["designation"]
					department, designation = get_department_designation(employee, e_department, e_designation, c_date, work_historys)
					key_data[key]["department"] = department
					key_data[key]["designation"] = designation

					# if work_historys.get(employee):
					# 	for work_history in work_historys[employee]:
					# 		if c_date >= getdate(work_history["from_date"]) and (not work_history["to_date"] or c_date <= getdate(work_history["to_date"])):
					# 			designation = work_history["designation"]
					# 			key_data[key]["designation"] = designation
					# 			department = work_history["department"]
					# 			key_data[key]["department"] = department

					# Pregnant
					if is_pregnant:
						if key_data[key]["normal_hours_float"] >= 4.26:
							key_data[key]["pregnant_hours_float"] = 1
						elif key_data[key]["normal_hours_float"] >= 3:
							key_data[key]["pregnant_hours_float"] = 0.5
						
						total_ot_hours = key_data[key]["ot1_hours_float"] + key_data[key]["ot2_hours_float"] + key_data[key]["sun_ot1_hours_float"] + key_data[key]["sun_ot2_hours_float"]
						if total_ot_hours > 0:
							key_data[key]["error"] = "@"
					
					# Baby
					if is_baby and designation in list_baby_designation:
						if key_data[key]["normal_hours_float"] >= 4.26:
							key_data[key]["baby_hours_float"] = 1
						elif key_data[key]["normal_hours_float"] >= 3:
							key_data[key]["baby_hours_float"] = 0.5
						
						total_ot_hours = key_data[key]["ot1_hours_float"] + key_data[key]["ot2_hours_float"] + key_data[key]["sun_ot1_hours_float"] + key_data[key]["sun_ot2_hours_float"]
						if total_ot_hours > 0:
							key_data[key]["error"] = "@"
					
					# Short Break Time
					setting_short_break_morning_from = "09:00:00"
					setting_short_break_morning_to = "09:02:00"
					setting_short_break_morning_from_float = to_timedelta(setting_short_break_morning_from).seconds/(60*60)
					setting_short_break_morning_to_float = to_timedelta(setting_short_break_morning_to).seconds/(60*60)
					setting_short_break_morning = cint(rounded((setting_short_break_morning_to_float - setting_short_break_morning_from_float)*60))

					setting_short_break_evening_from = "15:00:00"
					setting_short_break_evening_to = "15:02:00"
					setting_short_break_evening_from_float = to_timedelta(setting_short_break_evening_from).seconds/(60*60)
					setting_short_break_evening_to_float = to_timedelta(setting_short_break_evening_to).seconds/(60*60)
					setting_short_break_evening = cint(rounded((setting_short_break_evening_to_float - setting_short_break_evening_from_float)*60))
					
					short_break_mins_float = 0
					short_break_morning_hours_float = 0
					short_break_evening_hours_float = 0

					check_short_break_mins_float = True
					
					if shift == "sunday":
						check_short_break_mins_float = False
					
					if designation not in ["Bọ dây","thùa khuy","bartack/bọ","button/ đóng nút","Ironing/Ủi","Quấn nút","sewing assist/ phụ may","Sewing/May","Thread cut/ Cắt chỉ","LAY DAU NUT","LUON DAY","Hút bụi"]:
						check_short_break_mins_float = False

					if check_short_break_mins_float:
						if key_data[key].get("duty_in_float") and key_data[key].get("lunch_out_float"):
							short_break_morning_from_float = max(setting_short_break_morning_from_float, key_data[key]["duty_in_float"])
							short_break_morning_to_float = min(setting_short_break_morning_to_float, key_data[key]["lunch_out_float"])

							if key_data[key].get("break_in_1_float") and key_data[key].get("break_out_1_float"):
								if key_data[key]["break_in_1_float"] >= short_break_morning_from_float \
									and key_data[key]["break_in_1_float"] <= short_break_morning_to_float:
									short_break_morning_from_float =  key_data[key]["break_in_1_float"]
								
								if c_date >= getdate("2023-03-01") and key_data[key]["break_in_1_float"] <= short_break_morning_to_float \
									and key_data[key]["break_in_1_float"] >= short_break_morning_from_float:
									short_break_morning_from_float =  key_data[key]["break_in_1_float"]
								
								if c_date >= getdate("2023-03-01") and key_data[key]["break_out_1_float"] >= short_break_morning_from_float \
									and key_data[key]["break_out_1_float"] <= short_break_morning_to_float:
									short_break_morning_to_float =  key_data[key]["break_out_1_float"]							
								
							
							if short_break_morning_to_float > short_break_morning_from_float:
								if c_date >= getdate("2023-03-01") and key_data[key].get("break_out_1_float") and key_data[key].get("break_in_1_float") \
									and key_data[key]["break_out_1_float"] <= short_break_morning_from_float \
									and key_data[key]["break_in_1_float"] >= short_break_morning_to_float:
									short_break_morning_hours_float = 0
								else:
									short_break_morning_hours_float = ((short_break_morning_to_float*60 - short_break_morning_from_float*60))
									if short_break_morning_hours_float == 0.5:
										short_break_morning_hours_float = 1
									else:
										short_break_morning_hours_float = cint(rounded(short_break_morning_hours_float))
						
						if shift != "saturday" or c_date == getdate("2021-01-09") or c_date == getdate("2022-09-24"):
							if key_data[key].get("duty_out_float") and key_data[key].get("lunch_in_float"):
								short_break_evening_from_float = max(setting_short_break_evening_from_float, key_data[key]["lunch_in_float"])
								short_break_evening_to_float = min(setting_short_break_evening_to_float, key_data[key]["duty_out_float"])

								if key_data[key].get("break_in_2_float") and key_data[key].get("break_out_2_float"):
									if key_data[key]["break_in_2_float"] >= short_break_evening_from_float \
										and key_data[key]["break_in_2_float"] <= short_break_evening_to_float:
										short_break_evening_from_float =  key_data[key]["break_in_2_float"]
									
									if c_date >= getdate("2023-03-01") and key_data[key]["break_in_2_float"] <= short_break_evening_to_float \
									and key_data[key]["break_in_2_float"] >= short_break_evening_from_float:
										short_break_evening_from_float =  key_data[key]["break_in_2_float"]
									
									if c_date >= getdate("2023-03-01") and key_data[key]["break_out_2_float"] >= short_break_evening_from_float \
										and key_data[key]["break_out_2_float"] <= short_break_evening_to_float:
										short_break_evening_to_float =  key_data[key]["break_out_2_float"]
								
								if short_break_evening_to_float > short_break_evening_from_float:
									if c_date >= getdate("2023-03-01") and key_data[key].get("break_out_2_float") and key_data[key].get("break_in_2_float") \
										and key_data[key]["break_out_2_float"] <= short_break_evening_from_float \
										and key_data[key]["break_in_2_float"] >= short_break_evening_to_float:
										short_break_evening_hours_float = 0
									else:
										short_break_evening_hours_float = ((short_break_evening_to_float*60 - short_break_evening_from_float*60))
										if short_break_evening_hours_float == 0.5:
											short_break_evening_hours_float = 1
										else:
											short_break_evening_hours_float = cint(rounded(short_break_evening_hours_float))

					key_data[key]["short_break_mins_float"] = short_break_morning_hours_float + short_break_evening_hours_float
					
					#Validate OT show error
					if not settings[shift]["ot_enable"] :
						total_ot_hours = key_data[key]["ot1_hours_float"] + key_data[key]["ot2_hours_float"] + key_data[key]["sun_ot1_hours_float"] + key_data[key]["sun_ot2_hours_float"]
						if total_ot_hours > 0:
							key_data[key]["error"] = "@"

					# Display
					if key_data[key].get("duty_in"):
						if key_data[key]["duty_in_float"] >= morning_duty_in_display_from_float and key_data[key]["duty_in_float"] <= morning_duty_in_display_to_float:
							key_data[key]["duty_in"] = morning_duty_in_display
					
					if key_data[key].get("lunch_out"):
						if key_data[key]["lunch_out_float"] >= lunch_out_display_from_float and key_data[key]["lunch_out_float"] <= lunch_out_display_to_float:
							key_data[key]["lunch_out"] = lunch_out_display

					if key_data[key].get("lunch_in"):
						if key_data[key]["lunch_in_float"] >= lunch_in_display_from_float and key_data[key]["lunch_in_float"] <= lunch_in_display_to_float:
							key_data[key]["lunch_in"] = lunch_in_display
					
					if key_data[key].get("duty_out"):
						if key_data[key]["duty_out_float"] >= evening_duty_out_display_from_float and key_data[key]["duty_out_float"] <= evening_duty_out_display_to_float:
							key_data[key]["duty_out"] = evening_duty_out_display

					key_data[key]["duty_in"] = key_data[key].get("duty_in") or "--------"
					key_data[key]["lunch_out"] = key_data[key].get("lunch_out") or "--------"
					key_data[key]["lunch_in"] = key_data[key].get("lunch_in") or "--------"
					key_data[key]["duty_out"] = key_data[key].get("duty_out") or "--------"
					key_data[key]["break_out_1"] = key_data[key].get("break_out_1") or "--------"
					key_data[key]["break_in_1"] = key_data[key].get("break_in_1") or "--------"
					key_data[key]["break_out_2"] = key_data[key].get("break_out_2") or "--------"
					key_data[key]["break_in_2"] = key_data[key].get("break_in_2") or "--------"

					#Round hour
					key_data[key]["morning_float"] = truncate(key_data[key]["morning_float"], 2)
					key_data[key]["lunch_float"] = truncate(key_data[key]["lunch_float"], 2)
					key_data[key]["breaks_float"] = truncate(key_data[key]["breaks_float"], 2)
					key_data[key]["evening_float"] = truncate(key_data[key]["evening_float"], 2)
					key_data[key]["total_hours_float"] = truncate(key_data[key]["total_hours_float"], 2)
					key_data[key]["normal_hours_float"] = truncate(key_data[key]["normal_hours_float"], 2)
					key_data[key]["ot1_hours_float"] = truncate(key_data[key]["ot1_hours_float"], 2)
					key_data[key]["ot2_hours_float"] = truncate(key_data[key]["ot2_hours_float"], 2)
					key_data[key]["sun_ot1_hours_float"] = truncate(key_data[key]["sun_ot1_hours_float"], 2)
					key_data[key]["sun_ot2_hours_float"] = truncate(key_data[key]["sun_ot2_hours_float"], 2)

					row = None
					if filters.get("error"):
						if key_data[key]["error"] == filters.get("error"):
							row = key_data[key]
					else:
						row = key_data[key]

					if row:
						result.append(row)

	return result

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
			"width": 100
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
			"fieldname": "short_break_mins_float",
			"label": _("Short Break Mins"),
			"fieldtype": "Int",
			"width": 80
		},
		{
			"fieldname": "pregnant_hours_float",
			"label": _("Pregnant Hours"),
			"fieldtype": "Float",
			"precision": 1,
			"width": 80
		},
		{
			"fieldname": "baby_hours_float",
			"label": _("Baby Hours"),
			"fieldtype": "Float",
			"precision": 1,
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

def get_checkins(conditions, filters):

	query = """Select c.name as c_name, c.employee as employee, e.employee_name, e.employee_number, e.department, e.designation,
	c.log_type,	date(c.time) as c_date, time(c.time) as c_time, c.checkin_type, e.date_of_joining, e.relieving_date
	FROM `tabEmployee Checkin` c
	LEFT JOIN `tabEmployee` e ON  e.name = c.employee
	WHERE 1 %s
	ORDER BY c.employee, c.time asc
	""" %(conditions)

	data = frappe.db.sql(query, filters, as_dict=1)

	return data	

def get_conditions(filters):
	conditions = " "

	if not (filters.get("first_day")):
		if not (filters.get("month") and filters.get("year")):
			msgprint(_("Please select month and year"), raise_exception=1)

		filters["month"] = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
			"Dec"].index(filters.month) + 1
		
		filters["first_day"] = get_first_day(cstr(filters["month"]) + '-' + cstr(filters["year"]))
		filters["last_day"] = get_last_day(cstr(filters["month"]) + '-' + cstr(filters["year"]))
	else:
		filters["first_day"] = getdate(filters["first_day"])
		filters["last_day"] = getdate(filters["last_day"])

		filters["month"] = cint(filters["first_day"].month)
		filters["year"] = cint(filters["first_day"].year)
	
	filters["from_date"] = filters["first_day"]
	filters["to_date"] = add_days(filters["last_day"], 1)

	conditions = " and date(c.time) >= %(from_date)s and date(c.time) <= %(to_date)s"

	# conditions = " and date(c.time) = '2023-02-02' "

	if filters.get("company"): conditions += " and e.company = %(company)s"
	if filters.get("employee"): conditions += " and c.employee = %(employee)s"
	
	return conditions, filters	

def round_time_up(hour):
	remain = hour - math.floor(hour)
	if remain <= 0.25:
		return math.floor(hour)
	elif remain <= 0.75:
		return math.floor(hour) + 0.5
	elif remain <= 1:
		return math.floor(hour) + 1
		
def truncate(n, decimals=0):
	n = flt(n)
	return rounded(n,decimals)
	n = flt(n)
	if n <= 0:
		return n
	multiplier = 10 ** decimals
	return int(n * multiplier) / multiplier

def daterange(start_date, end_date): 
    for n in range(int ((end_date - start_date).days)+1): 
        yield start_date + timedelta(n)

def get_department_designation(employee, e_department, e_designation, c_date, work_historys):
	department = e_department
	designation = e_designation

	if work_historys.get(employee):
		for work_history in work_historys[employee]:
			if c_date >= getdate(work_history["from_date"]) and (not work_history["to_date"] or c_date <= getdate(work_history["to_date"])):
				department = work_history["department"]
				designation = work_history["designation"]
	
	return department, designation