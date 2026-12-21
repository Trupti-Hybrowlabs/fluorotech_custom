# Copyright (c) 2026, Trupti Ninghot and contributors
# For license information, please see license.txt

import re
import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 190},
        {"label": _("Moulding Press MC No"), "fieldname": "press_no", "fieldtype": "Data", "width": 140},
        {"label": _("Job Number"), "fieldname": "job_no", "fieldtype": "Data", "width": 110},
        {"label": _("Sales Order No."), "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 200},
        {"label": _("Item Code"), "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 130},
        {"label": _("Customer Name"), "fieldname": "customer_name", "fieldtype": "Data", "width": 170},
        {"label": _("Combine Material Name"), "fieldname": "material", "fieldtype": "Data", "width": 170},
        {"label": _("OD"), "fieldname": "od", "fieldtype": "Data", "width": 80},
        {"label": _("ID"), "fieldname": "id", "fieldtype": "Data", "width": 80},
        {"label": _("Length"), "fieldname": "length", "fieldtype": "Data", "width": 80},
        {"label": _("Delivery Date"), "fieldname": "delivery_date", "fieldtype": "Date", "width": 110},
        {"label": _("Rate"), "fieldname": "rate", "fieldtype": "Currency", "width": 100},
        {"label": _("Net Amount"), "fieldname": "net_amount", "fieldtype": "Currency", "width": 120},
        {"label": _("PO Qty"), "fieldname": "po_qty", "fieldtype": "Float", "width": 90},
        {"label": _("Pending Qty"), "fieldname": "pending_qty", "fieldtype": "Float", "width": 100},
    ]


def get_data(filters):
    conditions = ""
    values = {}

    if filters.get("customer"):
        conditions += " AND so.customer = %(customer)s"
        values["customer"] = filters["customer"]
    if filters.get("item_code"):
        conditions += " AND soi.item_code = %(item_code)s"
        values["item_code"] = filters["item_code"]
    if filters.get("job_no"):
        conditions += " AND soi.custom_job_number = %(job_no)s"
        values["job_no"] = filters["job_no"]
    if filters.get("sales_order"):
        conditions += " AND so.name = %(sales_order)s"
        values["sales_order"] = filters["sales_order"]
    if filters.get("press_no"):
        conditions += " AND item_cic.custom_moulding_machine_no = %(press_no)s"
        values["press_no"] = filters["press_no"]
    if filters.get("from_date"):
        conditions += " AND so.transaction_date >= %(from_date)s"
        values["from_date"] = filters["from_date"]
    if filters.get("to_date"):
        conditions += " AND so.transaction_date <= %(to_date)s"
        values["to_date"] = filters["to_date"]

    data = frappe.db.sql(f"""
        SELECT
            soi.name AS soi_name,
            wo2.name AS sf_wo,
            IFNULL(
                (SELECT CASE
                    WHEN w.custom_series = 'SF.####'
                         AND w.docstatus = 1
                         AND w.status IN ('Submitted', 'Not Started')
                         AND IFNULL(w.custom_sub_work_order_type, '') != 'Stock Bush Process'
                         AND IFNULL(w.custom_out_source_process, '') = ''
                    THEN IF(w.custom_material_transferred = 1, 'Material Transfer Completed', 'Transfer Pending')
                    ELSE w.status
                 END
                 FROM `tabWork Order` w WHERE w.name = wo2.name),
                IF(ppi.parent IS NOT NULL, 'Work Order Not Created', 'Production Plan Not Created')
            ) AS status,
            item_cic.custom_moulding_machine_no AS press_no,
            soi.custom_job_number AS job_no,
            soi.parent AS sales_order,
            soi.item_code AS item_code,
            so.customer_name AS customer_name,
            soi.custom_combine_material_name AS material,
            item_cic.custom_item_od AS od,
            item_cic.custom_item_id AS id,
            item_cic.custom_length AS length,
            so.delivery_date AS delivery_date,
            soi.rate AS rate,
            soi.amount AS net_amount,
            soi.qty AS po_qty,
            GREATEST(soi.qty - IFNULL(soi.delivered_qty, 0), 0) AS pending_qty
        FROM `tabSales Order Item` soi
        INNER JOIN `tabSales Order` so ON so.name = soi.parent
        LEFT JOIN `tabItem` item_cic ON item_cic.name = soi.item_code
        LEFT JOIN `tabProduction Plan Item Reference` ppr
            ON ppr.sales_order = soi.parent AND ppr.qty = soi.qty
        LEFT JOIN `tabProduction Plan Item` ppi
            ON ppi.item_code = soi.item_code
            AND (ppi.sales_order = soi.parent OR ppi.parent = ppr.parent)
            AND (ppi.custom_job_number = soi.custom_job_number
                 OR IFNULL(ppi.custom_job_number, '') = '')
        LEFT JOIN (
            SELECT production_plan_item, MAX(name) AS name
            FROM `tabProduction Plan Sub Assembly Item`
            GROUP BY production_plan_item
        ) ppsa ON ppsa.production_plan_item = ppi.name
        LEFT JOIN (
            SELECT production_plan, production_plan_sub_assembly_item,
                   MAX(name) AS name,
                   MAX(custom_mounlding_press_mc) AS custom_mounlding_press_mc
            FROM `tabWork Order`
            WHERE docstatus != 2
            GROUP BY production_plan, production_plan_sub_assembly_item
        ) wo2 ON wo2.production_plan = ppi.parent
             AND wo2.production_plan_sub_assembly_item = ppsa.name
        WHERE so.docstatus = 1 {conditions}
        ORDER BY
            ISNULL(item_cic.custom_moulding_machine_no),
            CAST(SUBSTRING_INDEX(item_cic.custom_moulding_machine_no, '-', -1) AS UNSIGNED),
            item_cic.custom_moulding_machine_no,
            so.delivery_date,
            soi.custom_job_number
    """, values, as_dict=1)

    seen = set()
    result = []
    for row in data:
        key = (row.get("soi_name"), row.get("sf_wo"))
        if key not in seen:
            seen.add(key)
            result.append(row)
    def press_key(row):
        p = row.get("press_no") or ""
        m = re.search(r"(\d+)\s*$", p)
        return (
            0 if p else 1,
            int(m.group(1)) if m else 0,
            p,
            str(row.get("delivery_date") or ""),
            row.get("job_no") or "",
        )

    result.sort(key=press_key)

    last_press = None
    for row in result:
        p = row.get("press_no")
        if p and p == last_press:
            row["press_no"] = None
        else:
            last_press = p

    return result