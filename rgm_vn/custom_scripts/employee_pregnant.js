frappe.ui.form.on("Employee Pregnant", {
	refresh: function(frm) {
		frm.add_custom_button(__("Leave Allocation"), function() {
            frappe.set_route("List", "Leave Allocation", {"reference_name": frm.doc.name});
        }, __("View"));
	}
});