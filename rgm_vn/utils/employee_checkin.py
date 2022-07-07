import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate, get_time, to_timedelta, get_datetime, get_timedelta

def validate(doc, method):
	doc.punch_datetime = doc.time
	if(doc.company=="RGM DaNang"):
		validate_DaNang(doc, method)

def validate_DaNang(doc, method):	
	if(doc.company=="RGM DaNang"):
		checkin_settings = frappe.db.sql("""SELECT checkin_settings 
			FROM `tabCheckin Settings by Department` cd
			LEFT JOIN `tabEmployee` e on e.department = cd.department
			where e.name = %(employee)s""",
			{
				"employee": doc.employee,
			}, as_list=1)
		
		if checkin_settings and checkin_settings[0][0] == "RGM DaNang Ca2":
			checkin_settings = "RGM DaNang Ca2"
		else:
			checkin_settings = "RGM DaNang Ca1"
		
		c_time = get_timedelta(doc.time)
		c_day =  getdate(doc.time).strftime("%a")

		if c_day == "Sat" or c_day == "Sun":
			checkin_settings = "RGM DaNang Ca1"
			
		# 06:45:00 => 07:15:59 = 07:16:00
		if c_time >= to_timedelta("06:45:00") and c_time <= to_timedelta("07:15:59"):
			doc.time= get_datetime(doc.time).replace(hour=7, minute=16)

		# 17:15:00 => 17:30:00 = 07:14:00
		elif c_time >= to_timedelta("17:15:00") and c_time <= to_timedelta("17:30:00"):
			doc.time= get_datetime(doc.time).replace(hour=17, minute=14)
			
		else:
			if checkin_settings == "RGM DaNang Ca2":
				#11:45:00 => 11:55:59 = 11:44:00
				if c_time >= to_timedelta("11:45:00") and c_time <= to_timedelta("11:55:59"):
					doc.time= get_datetime(doc.time).replace(hour=11, minute=44)
				#11:56:00 => 12:00:59 = 12:01:00
				elif c_time >= to_timedelta("11:56:00") and c_time <= to_timedelta("12:00:59"):
					doc.time= get_datetime(doc.time).replace(hour=12, minute=1)
			else:
				# 12:00:00 => 12:11:59 = 12:00:00
				if c_time >= to_timedelta("12:00:00") and c_time <= to_timedelta("12:11:59"):
					doc.time= get_datetime(doc.time).replace(hour=12, minute=0)
				
				# 12:12:00 => 12:15:59 = 12:15:00
				elif c_time >= to_timedelta("12:12:00") and c_time <= to_timedelta("12:15:59"):
					doc.time= get_datetime(doc.time).replace(hour=12, minute=15)


