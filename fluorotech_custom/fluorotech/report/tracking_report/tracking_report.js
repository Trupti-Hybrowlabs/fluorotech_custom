// Copyright (c) 2026, Trupti Ninghot and contributors
// For license information, please see license.txt

frappe.query_reports["Tracking Report"] = {
	filters: [
        {
            fieldname: "from_date",
            label: __("From Date (PO Enter Date)"),
            fieldtype: "Date",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            reqd: 0
        },
        {
            fieldname: "to_date",
            label: __("To Date (PO Enter Date)"),
            fieldtype: "Date",
            default: frappe.datetime.get_today(),
            reqd: 0
        },
        {
            fieldname: "customer",
            label: __("Customer"),
            fieldtype: "Link",
            options: "Customer",
            reqd: 0
        },
        {
            fieldname: "item_code",
            label: __("Item Code"),
            fieldtype: "Link",
            options: "Item",
            reqd: 0
        },
        {
            fieldname: "dev_or_production",
            label: __("Development / Production"),
            fieldtype: "Select",
            options: "\nDevelopment\nProduction",
            reqd: 0
        },
        {
            fieldname: "job_no",
            label: __("Job No"),
            fieldtype: "Data",
            reqd: 0
        },
        {
            fieldname: "po_no",
            label: __("PO No"),
            fieldtype: "Data",
            reqd: 0
        },
        {
            fieldname: "delivery_date",
            label: __("Delivery Date"),
            fieldtype: "Date",
            reqd: 0
        }
    ],
    formatter: function (value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);

        if (column.fieldname === "work_order_status" && data && data.work_order_status) {
            const s = data.work_order_status;
            let color = "gray";

            if (s.endsWith("Material Transfer Completed")) color = "purple";
            else if (s.endsWith("Completed")) color = "green";
            else if (s.endsWith("In Process")) color = "yellow";
            else if (s.endsWith("Transfer Pending") || s.endsWith("Not Started")) color = "orange";
            else if (s.endsWith("Draft")) color = "red";
            else if (s === "Work Order Created") color = "blue";
            else if (s === "Under Quality Inspection") color = "light-blue";
            else if (s === "Production Plan Not Created") color = "pink";
            else if (s === "Work Order Not Created") color = "cyan";
            else if (data.work_order_doctype === "Out Source Process") color = "purple";

            value = `<span class="indicator-pill ${color} ellipsis">${frappe.utils.escape_html(s)}</span>`;
        }
        return value;
    },
 
};