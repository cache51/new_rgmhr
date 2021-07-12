frappe.ui.form.on("Employee", {
    refresh:  function(frm) {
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