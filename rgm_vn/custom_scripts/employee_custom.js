frappe.ui.form.on("Employee", {
    refresh:  function(frm) {
        check_permission(frm);
        change_naming_series(frm);
    },
    company:  function(frm) {
        change_naming_series(frm);
    }
});

const change_naming_series = function(frm){
    if(frm.doc.__islocal && frm.doc.company == "RGM DaNang"){
        frm.set_value("naming_series", "R.#####");
    }
}

const check_permission = function(frm){
    if (!(frappe.user.has_role("HR User") || frappe.user.has_role("HR Manager"))) {
        frappe.show_not_permitted(__(frm.doc.doctype) + " " + __(frm.doc.name));
		return;
    }
}