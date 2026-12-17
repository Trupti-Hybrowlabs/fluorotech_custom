import frappe

def update_work_order_transfer_status(doc, method=None):
    if doc.purpose != "Material Transfer":
        return

    def get_work_orders(se):
        names = {w.strip() for w in (se.get("custom_work_orders") or "").split(",") if w.strip()}
        if se.get("work_order"):
            names.add(se.get("work_order"))
        return names

    for wo in get_work_orders(doc):
        if not frappe.db.exists("Work Order", wo):
            continue

        entries = frappe.get_all(
            "Stock Entry",
            filters={"purpose": "Material Transfer", "docstatus": ["<", 2]},
            or_filters=[
                ["work_order", "=", wo],
                ["custom_work_orders", "like", f"%{wo}%"],
            ],
            fields=["docstatus", "work_order", "custom_work_orders"],
        )

        statuses = {se.docstatus for se in entries if wo in get_work_orders(se)}

        value = 1 if (1 in statuses and 0 not in statuses) else 0
        frappe.db.set_value("Work Order", wo, "custom_material_transferred", value)

@frappe.whitelist()
def make_stock_entry_with_transfer_check(**kwargs):
    from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry

    kwargs.pop("cmd", None)

    if kwargs.get("purpose") == "Material Transfer for Manufacture":
        wo = frappe.db.get_value(
            "Work Order",
            kwargs.get("work_order_id"),
            ["custom_series", "custom_sub_work_order_type", "custom_material_transferred", "status"],
            as_dict=True,
        )

        if (
            wo
            and wo.custom_series == "SF.####"
            and wo.custom_sub_work_order_type != "Stock Bush Process"
            and wo.status == "Not Started"
            and not wo.custom_material_transferred
        ):
            frappe.throw("Please complete the Material Transfer before starting this Work Order.")

    return frappe.call(make_stock_entry, **kwargs)