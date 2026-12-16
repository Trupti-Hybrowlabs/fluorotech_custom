import frappe

def update_work_order_transfer_status(doc, method=None):
    wo = doc.get("work_order")

    if not wo or doc.purpose != "Material Transfer":
        return

    if not frappe.db.exists("Work Order", wo):
        return

    base = {"work_order": wo, "purpose": "Material Transfer"}

    draft = frappe.db.exists("Stock Entry", dict(base, docstatus=0))
    submitted = frappe.db.exists("Stock Entry", dict(base, docstatus=1))

    value = 1 if (submitted and not draft) else 0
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