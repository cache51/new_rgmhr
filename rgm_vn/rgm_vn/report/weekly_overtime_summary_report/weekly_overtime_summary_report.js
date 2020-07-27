// Copyright (c) 2016, vinhnguyen.t090@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Weekly Overtime Summary Report"] = {
	"filters": [
		{
			"fieldname":"period",
			"label": __("Period"),
			"fieldtype": "Select",
			options: [
				{ "value": "Week", "label": __("Week") },
				{ "value": "Month", "label": __("Month") },
				{ "value": "Year", "label": __("Year") }
			],
			"default": "Week"
		},
		{
			"fieldname":"over_week",
			"label": __("Over Week"),
			"fieldtype": "Int",
			"default": "12",
			"reqd": 0
		},
		{
			"fieldname":"over_month",
			"label": __("Over Month"),
			"fieldtype": "Int",
			"default": "30",
			"reqd": 0
		},
		{
			"fieldname":"over_year",
			"label": __("Over Year"),
			"fieldtype": "Int",
			"default": "300",
			"reqd": 0
		},
		{
			"fieldname":"report_date",
			"label": __("As on Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.get_today()
		},
		{
			"fieldname":"employee",
			"label": __("Employee"),
			"fieldtype": "Link",
			"options": "Employee",
			// "default":"HR-EMP-00446"
		},
		{
			"fieldname":"company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company"),
			"reqd": 1
		}
	]
};



