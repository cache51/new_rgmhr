// Copyright (c) 2021, vinhnguyen.t090@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Delete Employee Checkin', {
	delete: function(frm) {
		frappe.confirm(
			__('Are you sure you want to delete?'),
			function() {
				return  frappe.call({
					method: "rgm_vn.rgm_vn.doctype.delete_employee_checkin.delete_employee_checkin.delete_checkin",
					args: {
						checkin_date: frm.doc.checkin_date
					},
					callback: function(r) {
						if(r.message) {
							frappe.msgprint(r.message);
						}
					}
				});
			}
		);
	},
});
