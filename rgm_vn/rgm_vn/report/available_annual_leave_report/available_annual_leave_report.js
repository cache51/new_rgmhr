// Copyright (c) 2023, vinhnguyen.t090@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports['Available Annual Leave Report'] = {
	filters: [
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": "2022-10-31",
		},
		{
			fieldname:'company',
			label: __('Company'),
			fieldtype: 'Link',
			options: 'Company',
			reqd: 1,
			// default: frappe.defaults.get_user_default('Company')
			default: 'RGM DaNang'
		},
		{
			fieldname:'employee',
			label: __('Employee'),
			fieldtype: 'Link',
			options: 'Employee',
		},
		{
			fieldname:'department',
			label: __('Department'),
			fieldtype: 'Link',
			options: 'Department',
			default: 'Human Resources - RDN'
		},
		{
			fieldname:'leave_type',
			label: __('Leave Type'),
			fieldtype: 'Link',
			options: 'Leave Type',
			default: "Annual leave (F) - RDN"
		},
	]
};

