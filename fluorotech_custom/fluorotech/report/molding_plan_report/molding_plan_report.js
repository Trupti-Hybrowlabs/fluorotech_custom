// Copyright (c) 2026, Trupti Ninghot and contributors
// For license information, please see license.txt


frappe.query_reports["Molding Plan Report"] = {
    filters: [
        { fieldname: "from_date", label: __("From Date (SO Date)"), fieldtype: "Date",
          default: frappe.datetime.add_months(frappe.datetime.get_today(), -1) },
        { fieldname: "to_date", label: __("To Date (SO Date)"), fieldtype: "Date",
          default: frappe.datetime.get_today() },
        { fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
        { fieldname: "item_code", label: __("Item Code"), fieldtype: "Link", options: "Item" },
        { fieldname: "sales_order", label: __("Sales Order"), fieldtype: "Link", options: "Sales Order" },
        // { fieldname: "job_no", label: __("Job No"), fieldtype: "Data" },
        {
            fieldname: "press_no",
            label: __("Moulding Press MC No"),
            fieldtype: "Link",
            options: "Asset",
            get_query: function () {
                return { filters: { name: ["like", "Press No%"] } };
            }
        }
    ],
    formatter: function (value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);
        if (column.fieldname === "status" && data && data.status) {
            const s = data.status;
            let color = "gray";
            if (s === "Completed") color = "green";
            else if (s === "In Process") color = "yellow";
            else if (s === "Material Transfer Completed") color = "purple";
            else if (s === "Transfer Pending" || s === "Not Started") color = "orange";
            else if (s === "Draft" || s === "Stopped") color = "red";
            else if (s === "Submitted") color = "blue";
            value = `<span class="indicator-pill ${color} ellipsis">${frappe.utils.escape_html(s)}</span>`;
        }
        return value;
    }
};