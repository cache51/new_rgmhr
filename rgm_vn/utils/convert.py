import frappe
import json
from frappe import _, msgprint, throw
from frappe.utils import cstr, nowdate, cint, add_days, getdate

@frappe.whitelist()
def get_leave_application():
	_file = frappe.get_doc("File", {"file_url": "/private/files/leave_application_10.csv"})
	fcontent = _file.get_content()
	filename, file_extension = _file.get_extension()
	from frappe.utils.csvutils import read_csv_content
	rows = read_csv_content(fcontent, False)

	for row in rows:
		data = []
		date = getdate("2020-10-01")
		i = 0
		for cell in row[3:]:
			i += 1
			if i % 3 == 1:
				if cell:
					data.append(row[1])
					data.append(row[2])
					data.append(date.strftime("%Y-%m-%d"))
					data.append(date.strftime("%Y-%m-%d"))
					data.append(cell)
					
					print(data)
					data = []

				date = add_days(date, 1)