import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate, now_datetime, today
from erpnext.hr.doctype.employee.employee import get_all_employee_emails, get_employee_email

def validate(doc, method):
	#get last history
	last_contract_history = get_last_contract_history(doc)
	if last_contract_history:
		doc.contract_no = last_contract_history.contract_no
		doc.contract_type = last_contract_history.contract_type
		doc.probation_time_from = last_contract_history.from_date
		doc.probation_time_to = last_contract_history.to_date
	
	# Get last Internal Work History
	last_internal_work_history = get_last_internal_work_history(doc)
	if last_internal_work_history:
		doc.branch = last_internal_work_history.branch
		doc.department = last_internal_work_history.department
		doc.designation = last_internal_work_history.designation
		doc.grade = last_internal_work_history.grade


def rename(naming_series="R.#####"):

	like_name = None
	
	if naming_series=="R.#####":
		like_employee_number = "R0%"
	elif naming_series=="RGM.##":
		like_employee_number = "RGM%"

	if not like_employee_number:
		print("Error: not support this Naming Series")
		return

	employees = frappe.db.sql("""select name, employee_number from `tabEmployee`
        where employee_number LIKE %(like_employee_number)s 
			and name != employee_number 
		order by employee_number asc 
		limit 100 """,
		{
			"like_employee_number" : like_employee_number
		}, as_dict=1)

	for employee in employees:
		frappe.rename_doc("Employee", employee.name, employee.employee_number)
		print(employee.name, employee.employee_number)

	frappe.db.sql("""update `tabEmployee` 
		set naming_series = %(naming_series)s, employee = name
		where employee_number LIKE %(like_employee_number)s  and name != employee_number""",
		{
			"like_employee_number" : like_employee_number,
			"naming_series" : naming_series
		})
	
	print("Done")

YEAR_OLDS_MALE = {
	2024 : 61*12,
	2025 : 61*12+3,
	2026 : 61*12+6,
	2027 : 61*12+9,
	2028 : 62*12,
}

YEAR_OLDS_FEMALE = {
	2024 : 56*12+4,
	2025 : 56*12+8,
	2026 : 57*12,
	2027 : 57*12+4,
	2028 : 57*12+8,
	2029 : 58*12,
	2030 : 58*12+4,
	2031 : 58*12+8,
	2032 : 59*12,
	2033 : 59*12+4,
	2034 : 59*12+8,
	2035 : 60*12,
}

def get_list_old(last_day):
	
	year = cint(last_day.year)
	
	if year <= 2023:
		male = 60*12+4
		female = 55*12+4
	else:
		if year < 2028:
			male = YEAR_OLDS_MALE[year]
		else:
			male = YEAR_OLDS_MALE[2028]
		
		if year < 2035:
			female = YEAR_OLDS_FEMALE[year]
		else:
			female = YEAR_OLDS_FEMALE[2035]

	list_old = frappe.db.sql("""SELECT e.employee, e.gender, e.date_of_birth, 
			IF(e.gender="Female", DATE_ADD(e.date_of_birth, INTERVAL %(female)s MONTH), DATE_ADD(e.date_of_birth, INTERVAL %(male)s MONTH) ) as from_date
		FROM `tabEmployee` e
		WHERE 
			(e.gender="Female" AND DATE_ADD(e.date_of_birth, INTERVAL %(female)s MONTH) <= %(last_day)s)
			OR (e.gender="Male" AND DATE_ADD(e.date_of_birth, INTERVAL %(male)s MONTH) <= %(last_day)s)
	""", {
		"last_day" : last_day,
		"female" : female,
		"male" : male
	}, as_dict=1, debug=0)

	olds = frappe._dict()
	for d in list_old:
		olds[d.employee] = frappe._dict({
			"gender": d.gender,
			"date_of_birth": d.date_of_birth,
			"from_date": getdate(d.from_date)
		})

	return olds


def get_work_historys(first_day, last_day):
	#get list Employee Internal Work History
	list_work_history = frappe.db.sql("""SELECT h.parent as employee, h.from_date, COALESCE(h.to_date, %(last_day)s) as to_date,
			h.designation, h.department, h.grade
		FROM `tabEmployee Internal Work History` h
		WHERE (h.to_date >= %(first_day)s OR  h.to_date IS NULL) AND h.from_date <= %(last_day)s
		ORDER BY h.parent, h.from_date
	""", {
		"first_day" : first_day,
		"last_day" : last_day,
	}, as_dict=1, debug=0)

	work_historys = frappe._dict()
	for d in list_work_history:
		work_history = frappe._dict({
			"from_date": d.from_date,
			"to_date": d.to_date,
			"designation": d.designation,
			"department": d.department,
			"grade": d.grade,
		})
		if not work_historys.get(d.employee):
			work_historys[d.employee] = []
		work_historys[d.employee].append(work_history)
	
	return work_historys

def get_last_internal_work_history(doc):
	last_internal_work_history = None
	for internal_work_history in doc.internal_work_history:
		if not last_internal_work_history:
			last_internal_work_history = internal_work_history
		else:
			if getdate(internal_work_history.from_date) > getdate(last_internal_work_history.from_date):
				last_internal_work_history = internal_work_history
	
	return last_internal_work_history

def get_last_contract_history(doc):
	last_contract_history = None
	for contract_history in doc.contract_history:
		if not last_contract_history:
			last_contract_history = contract_history
		else:
			if getdate(contract_history.from_date) > getdate(last_contract_history.from_date):
				last_contract_history = contract_history

def update_date_of_birth_notification():
	year = cstr(now_datetime().year)
	holiday_list = "{0} VN Holidays".format(year)

	frappe.db.sql("""
		UPDATE `tabEmployee`
		SET date_of_birth_notification = STR_TO_DATE(CONCAT(YEAR(CURDATE()), DATE_FORMAT(date_of_birth, '-%m-%d')), '%Y-%m-%d')
		WHERE date_of_birth_notification is NULL
			   """)
	
	#get holidays
	holidays = []

	# holiday_list_doc = frappe.get_doc("Holiday List", holiday_list)
	# holidays = [d.holiday_date for d in holiday_list_doc.holidays]

	if holiday_list:
		holidays = [cstr(d.holiday_date) for d in frappe.db.sql("""select holiday_date from `tabHoliday` h1, `tabHoliday List` h2
			where h1.parent = h2.name and h2.name = %s""", (holiday_list), as_dict=1, debug=0)]
	
	# Loop to get employees with birthdays on holidays and update them
	while True:
		birthday_holidays = frappe.get_all("Employee",
			filters={"date_of_birth_notification": ["in", holidays]},
			fields=["name", "date_of_birth_notification"]
		)

		if not birthday_holidays:
			break

		for employee in birthday_holidays:
			print(employee.name)
			print(employee.date_of_birth_notification)
			frappe.db.sql("""
				UPDATE `tabEmployee` e
				SET e.date_of_birth_notification = e.date_of_birth_notification - INTERVAL 1 DAY
				WHERE e.name = %s
					   """,(employee.name))

def get_employees_who_are_born_today():
	"""Get all employee born today & group them based on their company"""
	return get_employees_having_an_event_today("birthday")


def get_employees_having_an_event_today(event_type):
	"""Get all employee who have `event_type` today
	& group them based on their company. `event_type`
	can be `birthday` or `work_anniversary`"""

	from collections import defaultdict

	# Set column based on event type
	if event_type == 'birthday':
		condition_column = 'date_of_birth_notification'
	elif event_type == 'work_anniversary':
		condition_column = 'date_of_joining'
	else:
		return

	employees_born_today = frappe.db.sql(f"""
			SELECT `prefered_email`, `company`, `company_email`, `user_id`, `employee_name` AS 'name', `image`, `date_of_joining`
			FROM `tabEmployee`
			WHERE {condition_column} = %(today)s
			AND
				`status` = 'Active'
		""", dict(today=today(), condition_column=condition_column), as_dict=1)

	grouped_employees = defaultdict(lambda: [])

	for employee_doc in employees_born_today:
		grouped_employees[employee_doc.get('company')].append(employee_doc)

	return grouped_employees

def send_happy_birthdays():
	employees_born_today = get_employees_who_are_born_today()

	for company, birthday_persons in employees_born_today.items():
		if len(birthday_persons) > 1:
			# special email for people sharing birthdays
			for person in birthday_persons:
				person_email = person["prefered_email"]
				employee_name = person["name"]
				# others = [d for d in birthday_persons if d != person]
				# reminder_text, message = get_happy_birthday_text_and_message(others)

				send_happy_birthday(person_email, employee_name)

# def get_happy_birthday_text_and_message(birthday_persons):
# 	if len(birthday_persons) == 1:
# 		birthday_person_text = birthday_persons[0]['name']
# 	else:
# 		# converts ["Jim", "Rim", "Dim"] to Jim, Rim & Dim
# 		person_names = [d['name'] for d in birthday_persons]
# 		birthday_person_text = comma_sep(person_names, frappe._("{0} & {1}"), False)

# 	reminder_text = _("Today is {0}'s birthday 🎉").format(birthday_person_text)
# 	message = _("A friendly reminder of an important date for our team.")
# 	message += "<br>"
# 	message += _("Everyone, let’s congratulate {0} on their birthday.").format(birthday_person_text)

# 	return reminder_text, message

def send_happy_birthday(recipients, employee_name):
	print("send_happy_birthday")
	print(recipients)
	print(employee_name)
	recipients = ["vinhbk2000@gmail.com", "dungpt@rgmdn.com"]
	frappe.sendmail(
		recipients=recipients,
		subject=_("Happy Birthday to You"),
		template="happy_birthday_employee",
		args=dict(
			employee_name= employee_name,
		),
		header=_("Happy Birthday to You")
	)