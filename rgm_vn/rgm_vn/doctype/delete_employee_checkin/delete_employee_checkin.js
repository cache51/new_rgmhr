// Copyright (c) 2021, vinhnguyen.t090@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Delete Employee Checkin', {
	delete: function(frm) {
		frappe.confirm(
			__('Are you sure you want to delete?'),
			function() {
				return frm.call({
					doc: me.frm.doc,
					method: 'delete',
					callback: function(r) {
					}
				});
			}
		);
	},
});
