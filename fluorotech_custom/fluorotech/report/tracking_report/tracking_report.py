# Copyright (c) 2026, Trupti Ninghot and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt
from io import BytesIO

from frappe.desk.query_report import get_report_doc
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def execute(filters=None):
    if not filters:
        filters = {}

    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        # ── ORDER / JOB INFO ──────────────────────────────────────────────
        {
            "label": _("Status"),
            "fieldname": "work_order_status",
            "fieldtype": "Data",
            "width": 160
        },
        {
            "label": _("Job No"),
            "fieldname": "job_no",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": _("Sales Order"),
            "fieldname": "sales_order_id",
            "fieldtype": "Link",
            "options": "Sales Order",
            "width": 200
        },
        # {
        #     "label": _("Development / Production"),
        #     "fieldname": "dev_or_production",
        #     "fieldtype": "Data",
        #     "width": 150
        # },
        {
            "label": _("Customer"),
            "fieldname": "customer",
            "fieldtype": "Link",
            "options": "Customer",
            "width": 150
        },
        {
            "label": _("PO No"),
            "fieldname": "po_no",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": _("SO Enter Date"),
            "fieldname": "po_enter_date",
            "fieldtype": "Date",
            "width": 110
        },
        {
            "label": _("PO Date"),
            "fieldname": "po_date",
            "fieldtype": "Date",
            "width": 100
        },
        {
            "label": _("Delivery Date"),
            "fieldname": "delivery_date",
            "fieldtype": "Date",
            "width": 110
        },
        {
            "label": _("CIC Item Code"),
            "fieldname": "cic_item_code",
            "fieldtype": "Link",
            "options": "Item",
            "width": 160
        },
        {
            "label": _("CIC Item Name"),
            "fieldname": "cic_item_name",
            "fieldtype": "Data",
            "width": 200
        },
        # {
        #     "label": _("SF Item Code"),
        #     "fieldname": "sf_item_code",
        #     "fieldtype": "Link",
        #     "options": "Item",
        #     "width": 160
        # },
        # {
        #     "label": _("SF Item Name"),
        #     "fieldname": "sf_item_name",
        #     "fieldtype": "Data",
        #     "width": 200
        # },
        {
            "label": _("Drawing Number"),
            "fieldname": "drawing_number",
            "fieldtype": "Data",
            "width": 130
        },
        {
            "label": _("POS No"),
            "fieldname": "pos_no",
            "fieldtype": "Data",
            "width": 90
        },
        # {
        #     "label": _("Dwg No. Avail/Not"),
        #     "fieldname": "dwg_available",
        #     "fieldtype": "Data",
        #     "width": 130
        # },
        {
            "label": _("Order Qty"),
            "fieldname": "order_qty",
            "fieldtype": "Float",
            "width": 90
        },
        {
            "label": _("Pending Qty"),
            "fieldname": "pending_qty",
            "fieldtype": "Float",
            "width": 110
        },
        {
            "label": _("Rate per Piece"),
            "fieldname": "rate_per_piece",
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "label": _("Total Cost"),
            "fieldname": "total_cost",
            "fieldtype": "Currency",
            "width": 110
        },
      
        # {
        #     "label": _("CIC Production Qty"),
        #     "fieldname": "cic_production_qty",
        #     "fieldtype": "Float",
        #     "width": 140
        # },
        # {
        #     "label": _("SF Production Qty"),
        #     "fieldname": "sf_production_qty",
        #     "fieldtype": "Float",
        #     "width": 140
        # },
        # {
        #     "label": _("Quality Accepted Qty"),
        #     "fieldname": "quality_accepted_qty",
        #     "fieldtype": "Float",
        #     "width": 140
        # },
        # {
        #     "label": _("Finish Stock Rejected Qty"),
        #     "fieldname": "finish_stock_rejected_qty",
        #     "fieldtype": "Float",
        #     "width": 170
        # },

        {
            "label": _("OD"),
            "fieldname": "od",
            "fieldtype": "Data",
            "width": 70
        },
        {
            "label": _("ID"),
            "fieldname": "id",
            "fieldtype": "Data",
            "width": 70
        },
        {
            "label": _("Length"),
            "fieldname": "length",
            "fieldtype": "Data",
            "width": 80
        },
        {
            "label": _("Width"),
            "fieldname": "width",
            "fieldtype": "Data",
            "width": 80
        },
        {
            "label": _("Thickness"),
            "fieldname": "thickness",
            "fieldtype": "Data",
            "width": 90
        },
        {
            "label": _("Moulding Qty Required"),
            "fieldname": "moulding_qty",
            "fieldtype": "Float",
            "width": 110
        },
        {
            "label": _("Material"),
            "fieldname": "material",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": _("Finish Stock Qty"),
            "fieldname": "finish_stock_qty",
            "fieldtype": "Float",
            "width": 120
        },
        {
            "label": _("Work Order Qty"),
            "fieldname": "work_order_qty",
            "fieldtype": "Float",
            "width": 120
        },
        {
            "label": _("Work Order Type"),
            "fieldname": "sub_work_order_type",
            "fieldtype": "Data",
            "width": 160
        },
        {
            "label": _("Work Order No"),
            "fieldname": "work_order_id",
            "fieldtype": "Dynamic Link",
            "options": "work_order_doctype",
            "width": 160
        },
       
        # {
        #     "label": _("No of Days for Dispatch"),
        #     "fieldname": "no_of_days_for_dispatch",
        #     "fieldtype": "Int",
        #     "width": 160
        # },

        # ── MOULDING ─────────────────────────────────────────────────────
        # {
        #     "label": _("Production Plan No"),
        #     "fieldname": "production_plan_no",
        #     "fieldtype": "Data",
        #     "width": 140
        # },
       
        # {
        #     "label": _("Moulding Production Plan Date"),
        #     "fieldname": "moulding_production_plan_date",
        #     "fieldtype": "Date",
        #     "width": 190
        # },
        # {
        #     "label": _("Moulding Date"),
        #     "fieldname": "moulding_date",
        #     "fieldtype": "Date",
        #     "width": 120
        # },
        {
            "label": _("Press No"),
            "fieldname": "press_no",
            "fieldtype": "Data",
            "width": 90
        },
        # {
        #     "label": _("Moulding Job Card No"),
        #     "fieldname": "moulding_job_card_no",
        #     "fieldtype": "Data",
        #     "width": 160
        # },
        {
            "label": _("Batch No"),
            "fieldname": "batch_no",
            "fieldtype": "Data",
            "width": 100
        },
        # {
        #     "label": _("Moulding Qty Produced"),
        #     "fieldname": "moulding_qty_produced",
        #     "fieldtype": "Float",
        #     "width": 160
        # },
        # {
        #     "label": _("Moulding Qty Rejected"),
        #     "fieldname": "moulding_qty_rejected",
        #     "fieldtype": "Float",
        #     "width": 160
        # },
        # {
        #     "label": _("Moulding Qty Accepted"),
        #     "fieldname": "moulding_qty_accepted",
        #     "fieldtype": "Float",
        #     "width": 160
        # },
        # {
        #     "label": _("Moulding Rejection Reason"),
        #     "fieldname": "moulding_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 180
        # },

        # ── SINTERING ────────────────────────────────────────────────────
        # {
        #     "label": _("Sintering Plan Date"),
        #     "fieldname": "sintering_plan_date",
        #     "fieldtype": "Date",
        #     "width": 140
        # },
        # {
        #     "label": _("Sintering Done Date"),
        #     "fieldname": "sintering_done_date",
        #     "fieldtype": "Date",
        #     "width": 140
        # },
        # {
        #     "label": _("Sintering Oven No"),
        #     "fieldname": "sintering_oven_no",
        #     "fieldtype": "Data",
        #     "width": 130
        # },
        # {
        #     "label": _("Sintering Qty Produced"),
        #     "fieldname": "sintering_qty_produced",
        #     "fieldtype": "Float",
        #     "width": 160
        # },
        # {
        #     "label": _("Sintering Qty Rejected"),
        #     "fieldname": "sintering_qty_rejected",
        #     "fieldtype": "Float",
        #     "width": 160
        # },
        # {
        #     "label": _("Sintering Qty Accepted"),
        #     "fieldname": "sintering_qty_accepted",
        #     "fieldtype": "Float",
        #     "width": 160
        # },
        # {
        #     "label": _("Sintering Rejection Reason"),
        #     "fieldname": "sintering_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 180
        # },

        # ── STRAIGHTENING ────────────────────────────────────────────────
        # {
        #     "label": _("Straightening Plan Date"),
        #     "fieldname": "straightening_plan_date",
        #     "fieldtype": "Date",
        #     "width": 170
        # },
        # {
        #     "label": _("Straightening Done Date"),
        #     "fieldname": "straightening_done_date",
        #     "fieldtype": "Date",
        #     "width": 170
        # },
        # {
        #     "label": _("Straightening Oven No"),
        #     "fieldname": "straightening_oven_no",
        #     "fieldtype": "Data",
        #     "width": 160
        # },
        # {
        #     "label": _("Straightening Qty Produced"),
        #     "fieldname": "straightening_qty_produced",
        #     "fieldtype": "Float",
        #     "width": 185
        # },
        # {
        #     "label": _("Straightening Qty Rejected"),
        #     "fieldname": "straightening_qty_rejected",
        #     "fieldtype": "Float",
        #     "width": 185
        # },
        # {
        #     "label": _("Straightening Qty Accepted"),
        #     "fieldname": "straightening_qty_accepted",
        #     "fieldtype": "Float",
        #     "width": 185
        # },
        # {
        #     "label": _("Straightening Rejection Reason"),
        #     "fieldname": "straightening_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 200
        # },

        # ── STAGE INSPECTION ─────────────────────────────────────────────
        # {
        #     "label": _("Observed OD"),
        #     "fieldname": "observed_od",
        #     "fieldtype": "Float",
        #     "width": 110
        # },
        # {
        #     "label": _("Observed ID"),
        #     "fieldname": "observed_id",
        #     "fieldtype": "Float",
        #     "width": 110
        # },
        # {
        #     "label": _("Observed Length"),
        #     "fieldname": "observed_length",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("Accepted Qty"),
        #     "fieldname": "stage_accepted_qty",
        #     "fieldtype": "Float",
        #     "width": 110
        # },
        # {
        #     "label": _("Rejected Qty"),
        #     "fieldname": "stage_rejected_qty",
        #     "fieldtype": "Float",
        #     "width": 110
        # },
        # {
        #     "label": _("Stage Rejection Reason"),
        #     "fieldname": "stage_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 170
        # },

        {"label": _("SF Status"), "fieldname": "sf_status", "fieldtype": "Data", "width": 220},
        {"label": _("SF Final Qty"), "fieldname": "sf_qty", "fieldtype": "Float", "width": 100},
        {"label": _("SF Date"), "fieldname": "sf_date", "fieldtype": "Date", "width": 110},
        {
            "label": _("SF Challan No"),
            "fieldname": "sf_challan_no",
            "fieldtype": "Data",
            "width": 160
        },
        {"label": _("CIC Status"), "fieldname": "cic_status", "fieldtype": "Data", "width": 130},
        {"label": _("CIC Qty"), "fieldname": "cic_qty", "fieldtype": "Float", "width": 100},
        {"label": _("CIC Date"), "fieldname": "cic_date", "fieldtype": "Date", "width": 110},

        # ── LATHE ────────────────────────────────────────────────────────
        # {
        #     "label": _("Lathe Production Plan Date"),
        #     "fieldname": "lathe_production_plan_date",
        #     "fieldtype": "Date",
        #     "width": 180
        # },
        # {
        #     "label": _("Lathe Production Date"),
        #     "fieldname": "lathe_production_date",
        #     "fieldtype": "Date",
        #     "width": 150
        # },
        # {
        #     "label": _("Lathe Job Card No"),
        #     "fieldname": "lathe_job_card_no",
        #     "fieldtype": "Data",
        #     "width": 140
        # },
        # {
        #     "label": _("Lathe Machine No"),
        #     "fieldname": "lathe_machine_no",
        #     "fieldtype": "Data",
        #     "width": 130
        # },
        # {
        #     "label": _("Lathe Qty Produced"),
        #     "fieldname": "lathe_qty_produced",
        #     "fieldtype": "Float",
        #     "width": 140
        # },
        # {
        #     "label": _("Lathe Qty Rejected"),
        #     "fieldname": "lathe_qty_rejected",
        #     "fieldtype": "Float",
        #     "width": 140
        # },
        # {
        #     "label": _("Lathe Qty Accepted"),
        #     "fieldname": "lathe_qty_accepted",
        #     "fieldtype": "Float",
        #     "width": 140
        # },
        # {
        #     "label": _("Lathe Rejection Reason"),
        #     "fieldname": "lathe_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 160
        # },

        # ── CNC ──────────────────────────────────────────────────────────
        # {
        #     "label": _("CNC Production Plan Date"),
        #     "fieldname": "cnc_production_plan_date",
        #     "fieldtype": "Date",
        #     "width": 175
        # },
        # {
        #     "label": _("CNC Production Date"),
        #     "fieldname": "cnc_production_date",
        #     "fieldtype": "Date",
        #     "width": 150
        # },
        # {
        #     "label": _("CNC Job Card No"),
        #     "fieldname": "cnc_job_card_no",
        #     "fieldtype": "Data",
        #     "width": 140
        # },
        # {
        #     "label": _("CNC Machine No"),
        #     "fieldname": "cnc_machine_no",
        #     "fieldtype": "Data",
        #     "width": 130
        # },
        # {
        #     "label": _("CNC Qty Produced"),
        #     "fieldname": "cnc_qty_produced",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("CNC Qty Rejected"),
        #     "fieldname": "cnc_qty_rejected",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("CNC Qty Accepted"),
        #     "fieldname": "cnc_qty_accepted",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("CNC Rejection Reason"),
        #     "fieldname": "cnc_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 160
        # },

        # ── VNC ──────────────────────────────────────────────────────────
        # {
        #     "label": _("VMC Production Plan Date"),
        #     "fieldname": "vnc_production_plan_date",
        #     "fieldtype": "Date",
        #     "width": 175
        # },
        # {
        #     "label": _("VMC Production Date"),
        #     "fieldname": "vnc_production_date",
        #     "fieldtype": "Date",
        #     "width": 150
        # },
        # {
        #     "label": _("VMC Job Card No"),
        #     "fieldname": "vnc_job_card_no",
        #     "fieldtype": "Data",
        #     "width": 140
        # },
        # {
        #     "label": _("VMC Machine No"),
        #     "fieldname": "vnc_machine_no",
        #     "fieldtype": "Data",
        #     "width": 130
        # },
        # {
        #     "label": _("VMC Qty Produced"),
        #     "fieldname": "vnc_qty_produced",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("VMC Qty Rejected"),
        #     "fieldname": "vnc_qty_rejected",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("VMC Qty Accepted"),
        #     "fieldname": "vnc_qty_accepted",
        #     "fieldtype": "Float",
        #     "width": 130
        # },
        # {
        #     "label": _("VMC Rejection Reason"),
        #     "fieldname": "vnc_rejection_reason",
        #     "fieldtype": "Data",
        #     "width": 160
        # },
        {
            "label": _("CIC Challan No"),
            "fieldname": "cic_challan_no",
            "fieldtype": "Data",
            "width": 160
        },

        # ── FINAL INSPECTION ─────────────────────────────────────────────
        {
            "label": _("FG Material Received Date"),
            "fieldname": "custom_fg_material_receipt_date",
            "fieldtype": "Date",
            "width": 175
        },
        {
            "label": _("Material Inspection Date"),
            "fieldname": "material_inspection_date",
            "fieldtype": "Date",
            "width": 170
        },
        {
            "label": _("Quantity Inspected"),
            "fieldname": "quantity_inspected",
            "fieldtype": "Float",
            "width": 140
        },
        {
            "label": _("Final Qty Rejected"),
            "fieldname": "final_qty_rejected",
            "fieldtype": "Float",
            "width": 140
        },
        {
            "label": _("Final Qty Accepted"),
            "fieldname": "final_qty_accepted",
            "fieldtype": "Float",
            "width": 140
        },
        {
            "label": _("% Rejection"),
            "fieldname": "percent_rejection",
            "fieldtype": "Percent",
            "width": 110
        },
        {
            "label": _("Cost of Rejection"),
            "fieldname": "cost_of_rejection",
            "fieldtype": "Currency",
            "width": 140
        },
        # {
        #     "label": _("Inspected By"),
        #     "fieldname": "inspected_by",
        #     "fieldtype": "Data",
        #     "width": 130
        # },

        # ── DISPATCH ─────────────────────────────────────────────────────
        {
            "label": _("PDI No"),
            "fieldname": "pdi_no",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": _("Invoice No"),
            "fieldname": "invoice_no",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": _("Invoice Date"),
            "fieldname": "invoice_date",
            "fieldtype": "Date",
            "width": 110
        },
        {
            "label": _("Quantity Dispatched"),
            "fieldname": "quantity_dispatched",
            "fieldtype": "Float",
            "width": 150
        },
        {
            "label": _("DN Number"),
            "fieldname": "dn_number",
            "fieldtype": "Data",
            "width": 110
        },
        {
            "label": _("Delivery Rating"),
            "fieldname": "delivery_rating",
            "fieldtype": "Data",
            "width": 120
        },
        
    ]


def get_sintering_straightening_select():
    sintering = """
        wo_sint.sintering_plan_date,
        DATE_ADD(wo_sint.sintering_plan_date, INTERVAL 1 DAY) AS sintering_done_date,
        wo2.custom_oven_no AS sintering_oven_no,
        wo_sint.sintering_qty_produced,
        wo_sint.sintering_qty_rejected,
        wo_sint.sintering_qty_accepted,
        wo_sint.sintering_rejection_reason"""

    straightening = """
        wo_str.straightening_plan_date,
        DATE_ADD(wo_str.straightening_plan_date, INTERVAL 1 DAY) AS straightening_done_date,
        wo2.custom_oven_no AS straightening_oven_no,
        wo_str.straightening_qty_produced,
        wo_str.straightening_qty_rejected,
        wo_str.straightening_qty_accepted,
        wo_str.straightening_rejection_reason"""

    molding = """
        wo_mold.moulding_date,
        wo_mold.moulding_qty_produced,
        wo_mold.moulding_qty_rejected,
        wo_mold.moulding_qty_accepted,
        wo_mold.moulding_rejection_reason"""

    lathe = """
        NULL AS lathe_production_plan_date,
        wo_lathe.lathe_production_date,
        wo_lathe.lathe_machine_no,
        wo_lathe.lathe_qty_produced,
        wo_lathe.lathe_qty_rejected,
        wo_lathe.lathe_qty_accepted,
        wo_lathe.lathe_rejection_reason"""

    cnc = """
        NULL AS cnc_production_plan_date,
        wo_cnc.cnc_production_date,
        wo_cnc.cnc_machine_no,
        wo_cnc.cnc_qty_produced,
        wo_cnc.cnc_qty_rejected,
        wo_cnc.cnc_qty_accepted,
        wo_cnc.cnc_rejection_reason"""

    vnc = """
        NULL AS vnc_production_plan_date,
        wo_vnc.vnc_production_date,
        wo_vnc.vnc_machine_no,
        wo_vnc.vnc_qty_produced,
        wo_vnc.vnc_qty_rejected,
        wo_vnc.vnc_qty_accepted,
        wo_vnc.vnc_rejection_reason"""

    return sintering, straightening, molding, lathe, cnc, vnc


def get_process_ct_joins():
    return """
        LEFT JOIN (
            SELECT
                parent,
                MAX(date) AS sintering_plan_date,
                SUM(qty_produced) AS sintering_qty_produced,
                SUM(rejection_qty) AS sintering_qty_rejected,
                SUM(qty_accepted) AS sintering_qty_accepted,
                GROUP_CONCAT(DISTINCT remark SEPARATOR ', ') AS sintering_rejection_reason
            FROM `tabProcess CT`
            WHERE parentfield = 'custom_process_tracking' AND process_ct = 'Sintering'
            GROUP BY parent
        ) wo_sint ON wo_sint.parent = wo2.name

        LEFT JOIN (
            SELECT
                parent,
                MAX(date) AS straightening_plan_date,
                SUM(qty_produced) AS straightening_qty_produced,
                SUM(rejection_qty) AS straightening_qty_rejected,
                SUM(qty_accepted) AS straightening_qty_accepted,
                GROUP_CONCAT(DISTINCT remark SEPARATOR ', ') AS straightening_rejection_reason
            FROM `tabProcess CT`
            WHERE parentfield = 'custom_process_tracking' AND process_ct = 'Straightening'
            GROUP BY parent
        ) wo_str ON wo_str.parent = wo2.name

        LEFT JOIN (
            SELECT
                parent,
                MAX(date) AS moulding_date,
                SUM(qty_produced) AS moulding_qty_produced,
                SUM(rejection_qty) AS moulding_qty_rejected,
                SUM(qty_accepted) AS moulding_qty_accepted,
                GROUP_CONCAT(DISTINCT remark SEPARATOR ', ') AS moulding_rejection_reason
            FROM `tabProcess CT`
            WHERE parentfield = 'custom_process_tracking' AND process_ct = 'Molding'
            GROUP BY parent
        ) wo_mold ON wo_mold.parent = wo2.name

        LEFT JOIN (
            SELECT
                parent,
                MAX(production_date) AS lathe_production_date,
                GROUP_CONCAT(DISTINCT machine_no SEPARATOR ', ') AS lathe_machine_no,
                SUM(qty_produced) AS lathe_qty_produced,
                SUM(qty_rejected) AS lathe_qty_rejected,
                SUM(qty_accepted) AS lathe_qty_accepted,
                GROUP_CONCAT(DISTINCT rejection_reason SEPARATOR ', ') AS lathe_rejection_reason
            FROM `tabCIC Process CT`
            WHERE parentfield = 'custom_process' AND cic_process_ct = 'Lathe'
            GROUP BY parent
        ) wo_lathe ON wo_lathe.parent = wo.name

        LEFT JOIN (
            SELECT
                parent,
                MAX(production_date) AS cnc_production_date,
                GROUP_CONCAT(DISTINCT machine_no SEPARATOR ', ') AS cnc_machine_no,
                SUM(qty_produced) AS cnc_qty_produced,
                SUM(qty_rejected) AS cnc_qty_rejected,
                SUM(qty_accepted) AS cnc_qty_accepted,
                GROUP_CONCAT(DISTINCT rejection_reason SEPARATOR ', ') AS cnc_rejection_reason
            FROM `tabCIC Process CT`
            WHERE parentfield = 'custom_process' AND cic_process_ct = 'CNC'
            GROUP BY parent
        ) wo_cnc ON wo_cnc.parent = wo.name

        LEFT JOIN (
            SELECT
                parent,
                MAX(production_date) AS vnc_production_date,
                GROUP_CONCAT(DISTINCT machine_no SEPARATOR ', ') AS vnc_machine_no,
                SUM(qty_produced) AS vnc_qty_produced,
                SUM(qty_rejected) AS vnc_qty_rejected,
                SUM(qty_accepted) AS vnc_qty_accepted,
                GROUP_CONCAT(DISTINCT rejection_reason SEPARATOR ', ') AS vnc_rejection_reason
            FROM `tabCIC Process CT`
            WHERE parentfield = 'custom_process' AND cic_process_ct = 'VMC'
            GROUP BY parent
        ) wo_vnc ON wo_vnc.parent = wo.name
    """

def get_qi_pivot_join():
    return """
        LEFT JOIN (
            SELECT
                qi.reference_name AS se_name,
                MAX(CASE WHEN qic.parameter = 'OD' THEN qic.value END) AS observed_od,
                MAX(CASE WHEN qic.parameter = 'ID' THEN qic.value END) AS observed_id,
                MAX(CASE WHEN qic.parameter = 'Length' THEN qic.value END) AS observed_length,
                MAX(CASE WHEN qic.parameter = 'Accepted Quantity' THEN qic.value END) AS stage_accepted_qty,
                MAX(CASE WHEN qic.parameter = 'Rejected Quantity' THEN qic.value END) AS stage_rejected_qty,
                MAX(CASE WHEN qic.parameter = 'Quantity Inspected' THEN qic.value END) AS quantity_inspected,
                MAX(CASE WHEN qic.parameter = 'Rejected Qty' THEN qic.value END) AS final_qty_rejected,
                MAX(CASE WHEN qic.parameter = 'Accepted Qty' THEN qic.value END) AS final_qty_accepted,
                MAX(CASE WHEN qic.parameter = '%% Rejection' THEN qic.value END) AS percent_rejection,
                MAX(CASE WHEN qic.parameter = 'Cost of Rejection' THEN qic.value END) AS cost_of_rejection,
                MAX(qi.inspected_by) AS inspected_by,
                MAX(qi.custom_pdi_no) AS custom_pdi_no

            FROM `tabQuality Inspection` qi
            INNER JOIN `tabQuality Inspection CT` qic
                ON qic.parent = qi.name
            WHERE qi.reference_type = 'Stock Entry'
            GROUP BY qi.reference_name
        ) qi_pivot ON qi_pivot.se_name = se.name
    """

def get_stock_entry_join():
    return """
        LEFT JOIN (
            SELECT
                work_order,
                MAX(name) AS name,
                SUM(fg_completed_qty) AS cic_production_qty
            FROM `tabStock Entry`
            WHERE docstatus = 1
              AND purpose = 'Manufacture'
            GROUP BY work_order
        ) se ON se.work_order = wo.name
    """

def get_stock_entry_join_sf():
    return """
        LEFT JOIN (
            SELECT
                work_order,
                MAX(name) AS name,
                SUM(fg_completed_qty) AS sf_production_qty
            FROM `tabStock Entry`
            WHERE docstatus = 1
              AND purpose = 'Manufacture'
            GROUP BY work_order
        ) se2 ON se2.work_order = wo2.name
    """

def get_bin_join():
    return """
        LEFT JOIN `tabBin` bin
            ON bin.item_code = soi.item_code
            AND bin.warehouse = %(finish_warehouse)s
    """

def get_qi_pivot_join_sf():
    return """
        LEFT JOIN (
            SELECT
                qi.reference_name AS se_name,
                MAX(CASE WHEN qic.parameter = 'OD' THEN qic.value END) AS observed_od,
                MAX(CASE WHEN qic.parameter = 'ID' THEN qic.value END) AS observed_id,
                MAX(CASE WHEN qic.parameter = 'Length' THEN qic.value END) AS observed_length,
                MAX(CASE WHEN qic.parameter = 'Accepted Quantity' THEN qic.value END) AS stage_accepted_qty,
                MAX(CASE WHEN qic.parameter = 'Rejected Quantity' THEN qic.value END) AS stage_rejected_qty,
                MAX(CASE WHEN qic.parameter = 'Reason' THEN qic.value END) AS stage_rejection_reason 

            FROM `tabQuality Inspection` qi
            INNER JOIN `tabQuality Inspection CT` qic
                ON qic.parent = qi.name
            WHERE qi.reference_type = 'Stock Entry'
            GROUP BY qi.reference_name
        ) qi_pivot_sf ON qi_pivot_sf.se_name = se2.name
    """

def get_delivery_note_join():
    return """
        LEFT JOIN (
            SELECT
                jnc.parent AS wo_name,
                MAX(dn.custom_invoice_no) AS custom_invoice_no,
                MAX(jnc.sales_orders) AS sales_order_id,
                MAX(dn.custom_invoice_date) AS custom_invoice_date,
                SUM(dni.qty) AS quantity_dispatched,
                MAX(dn.name) AS dn_name
            FROM `tabJob Number CT` jnc
            LEFT JOIN `tabDelivery Note Item` dni
                ON dni.against_sales_order = jnc.sales_orders
            LEFT JOIN `tabDelivery Note` dn
                ON dn.name = dni.parent
                AND dn.docstatus = 1
            WHERE jnc.parentfield = 'custom_job_number'
            GROUP BY jnc.parent
        ) dn ON dn.wo_name = wo.name
    """

def get_ppr_join():
    return """
        LEFT JOIN `tabProduction Plan Item Reference` ppr
            ON  ppr.sales_order = soi.parent
            AND ppr.qty         = soi.qty
    """

def get_finish_stock_map(soi_names):
    soi_names = list({n for n in soi_names if n})
    if not soi_names:
        return {}

    result = {}
    for doctype in ("Finish Stock", "Out Source Process"):
        rows = frappe.db.sql(
            f"""
            SELECT fsp.sales_order_item AS soi_name, fs.name AS doc_name,
                   fsp.custom_target_store AS store, fsp.planned_qty AS planned_qty,
                   fsp.produced_qty AS produced_qty
            FROM `tabProduction Plan Item` fsp
            INNER JOIN `tab{doctype}` fs ON fs.name = fsp.parent
            WHERE fsp.parenttype = %(doctype)s
              AND fs.docstatus = 1
              AND fsp.sales_order_item IN %(names)s
            UNION
            SELECT fsr.sales_order_item, fs.name,
                   fsp.custom_target_store, fsp.planned_qty, fsp.produced_qty
            FROM `tabProduction Plan Item Reference` fsr
            INNER JOIN `tab{doctype}` fs ON fs.name = fsr.parent
            LEFT JOIN `tabProduction Plan Item` fsp
                ON fsp.parent = fsr.parent
                AND fsp.parenttype = %(doctype)s
                AND fsp.sales_order_item = fsr.item_reference
            WHERE fsr.parenttype = %(doctype)s
              AND fs.docstatus = 1
              AND fsr.sales_order_item IN %(names)s
            """,
            {"names": soi_names, "doctype": doctype},
            as_dict=1,
        )

        grouped = {}
        for r in rows:
            entry = grouped.setdefault(r.soi_name, {"names": set(), "stores": set(), "qty": {}})
            entry["names"].add(r.doc_name)
            qty = r.produced_qty if doctype == "Out Source Process" else r.planned_qty
            entry["qty"][r.doc_name] = max(entry["qty"].get(r.doc_name, 0), flt(qty))
            if r.store:
                entry["stores"].add(r.store)

        for soi_name, entry in grouped.items():
            item = result.setdefault(soi_name, {"ids": {}, "stores": "", "qty": 0})
            item["ids"][doctype] = ", ".join(sorted(entry["names"]))
            item["qty"] += sum(entry["qty"].values())
            if doctype == "Out Source Process":
                item["stores"] = ", ".join(sorted(entry["stores"]))
    return result

def get_data(filters):
    conditions = ""
    values = {}
    values["finish_warehouse"] = "Finish Stock Store – FEPL"

    if filters.get("customer"):
        conditions += " AND so.customer = %(customer)s"
        values["customer"] = filters["customer"]

    if filters.get("item_code"):
        conditions += " AND (soi.item_code = %(item_code)s OR REPLACE(soi.item_code, 'CIC', 'SF') = %(item_code)s)"
        values["item_code"] = filters["item_code"]

    if filters.get("dev_or_production"):
        conditions += " AND soi.custom_type = %(dev_or_production)s"
        values["dev_or_production"] = filters["dev_or_production"]

    if filters.get("job_no"):
        conditions += " AND soi.custom_job_number = %(job_no)s"
        values["job_no"] = filters["job_no"]

    if filters.get("po_no"):
        conditions += " AND so.po_no = %(po_no)s"
        values["po_no"] = filters["po_no"]

    if filters.get("delivery_date"):
        conditions += " AND so.delivery_date = %(delivery_date)s"
        values["delivery_date"] = filters["delivery_date"]

    if filters.get("from_date"):
        conditions += " AND so.transaction_date >= %(from_date)s"
        values["from_date"] = filters["from_date"]

    if filters.get("to_date"):
        conditions += " AND so.transaction_date <= %(to_date)s"
        values["to_date"] = filters["to_date"]

    sint_select, str_select, mold_select, lathe_select, cnc_select, vnc_select = get_sintering_straightening_select()
    process_joins = get_process_ct_joins() + get_stock_entry_join() + get_qi_pivot_join() + get_stock_entry_join_sf() + get_qi_pivot_join_sf() + get_delivery_note_join() + get_bin_join()

    query1 = """
        SELECT
            soi.name                                            AS soi_name,
            soi.custom_job_number                               AS job_no,
            soi.custom_pos_no                                   AS pos_no,
            so.transaction_date                                 AS po_enter_date,
            soi.custom_type                                     AS dev_or_production,
            so.customer                                         AS customer,
            soi.item_code                                       AS cic_item_code,
            item_cic.item_name                                  AS cic_item_name,   
            REPLACE(soi.item_code, 'CIC', 'SF')                 AS sf_item_code,
            item_sf.item_name                                   AS sf_item_name,   
            soi.qty                                             AS order_qty,
            GREATEST(soi.qty - IFNULL(soi.delivered_qty, 0), 0) AS pending_qty,
            so.po_no                                            AS po_no,
            so.po_date                                          AS po_date,
            item_cic.custom_item_od                             AS od,
            item_cic.custom_item_id                             AS id,
            item_cic.custom_length                              AS length,
            item_cic.custom_width                               AS width,
            item_cic.custom_thickness                           AS thickness,
            soi.custom_drawing_no                               AS drawing_number,
            so.delivery_date                                    AS delivery_date,
            soi.rate                                            AS rate_per_piece,
            soi.amount                                          AS total_cost,
            NULL                                                AS dwg_available,
            bin.actual_qty                                      AS finish_stock_qty,
            NULL                                                AS quality_accepted_qty,
            NULL                                                AS finish_stock_rejected_qty,
            NULL                                                AS moulding_qty,
            soi.custom_combine_material_name                    AS material,
            NULL                                                AS no_of_days_for_dispatch,
            ppi.parent                                          AS production_plan_no,
            pp.posting_date                                     AS moulding_production_plan_date,
            wo2.custom_moulding_completed_date                  AS moulding_date,
            wo2.custom_mounlding_press_mc                       AS press_no,
            NULL                                                AS moulding_job_card_no,
            (SELECT woi.custom_batch_display 
            FROM `tabWork Order Item` woi 
            WHERE woi.parent = wo2.name 
            LIMIT 1)                                           AS batch_no,
            {mold_select},
            {sint_select},
            {str_select},
            qi_pivot_sf.observed_od,
            qi_pivot_sf.observed_id,
            qi_pivot_sf.observed_length,
            qi_pivot_sf.stage_accepted_qty,
            qi_pivot_sf.stage_rejected_qty,
            qi_pivot_sf.stage_rejection_reason AS stage_rejection_reason,
            wo.custom_challan_no  AS cic_challan_no,
            se.cic_production_qty                              AS cic_production_qty,
            se2.sf_production_qty                              AS sf_production_qty,
            wo2.custom_challan_no AS sf_challan_no,
                        (SELECT CASE
                WHEN w.custom_series = 'SF.####'
                     AND w.docstatus = 1
                     AND w.status IN ('Submitted', 'Not Started')
                     AND IFNULL(w.custom_sub_work_order_type, '') != 'Stock Bush Process'
                     AND IFNULL(w.custom_out_source_process, '') = ''
                THEN IF(w.custom_material_transferred = 1, 'Material Transfer Completed', 'Transfer Pending')
                ELSE w.status
             END
             FROM `tabWork Order` w WHERE w.name = wo2.name)    AS sf_status,
            (SELECT s.fg_completed_qty FROM `tabStock Entry` s
             WHERE s.work_order = wo2.name AND s.docstatus = 1 AND s.purpose = 'Manufacture'
             ORDER BY s.posting_date DESC, s.posting_time DESC, s.creation DESC
             LIMIT 1)                                            AS sf_qty,
            (SELECT DATE(w.actual_end_date) FROM `tabWork Order` w
             WHERE w.name = wo2.name AND w.status = 'Completed') AS sf_date,
            (SELECT w.status FROM `tabWork Order` w WHERE w.name = wo.name) AS cic_status,
            (SELECT s.fg_completed_qty FROM `tabStock Entry` s
             WHERE s.work_order = wo.name AND s.docstatus = 1 AND s.purpose = 'Manufacture'
             ORDER BY s.posting_date DESC, s.posting_time DESC, s.creation DESC
             LIMIT 1)                                            AS cic_qty,
            (SELECT DATE(w.actual_end_date) FROM `tabWork Order` w
             WHERE w.name = wo.name AND w.status = 'Completed')  AS cic_date,
            {lathe_select},
            {cnc_select},
            {vnc_select},
            wo.custom_fg_material_receipt_date,
            NULL AS material_inspection_date,
            qi_pivot.quantity_inspected,
            qi_pivot.final_qty_rejected,
            qi_pivot.final_qty_accepted,
            qi_pivot.percent_rejection,
            qi_pivot.cost_of_rejection,
            qi_pivot.inspected_by,
            qi_pivot.custom_pdi_no AS pdi_no,
            dn.custom_invoice_no AS invoice_no,
            soi.parent AS sales_order_id,
            dn.custom_invoice_date AS invoice_date,
            dn.quantity_dispatched AS quantity_dispatched,
            dn.dn_name AS dn_number,
            NULL AS delivery_rating,
            CASE 
                WHEN wo.name IS NOT NULL THEN 'Work Order Created'
                WHEN ppi.parent IS NOT NULL THEN 'Work Order Not Created'
                ELSE 'Production Plan Not Created'
            END AS work_order_status,
            wo.name                                             AS work_order_id,
            wo.qty                          AS work_order_qty,
            wo2.custom_sub_work_order_type  AS sub_work_order_type
        FROM
            `tabSales Order Item` soi
        INNER JOIN `tabSales Order` so ON so.name = soi.parent
        LEFT JOIN `tabItem` item_cic ON item_cic.name = soi.item_code
        LEFT JOIN `tabItem` item_sf  ON item_sf.name  = REPLACE(soi.item_code, 'CIC', 'SF')    
        {ppr_join}
        LEFT JOIN `tabProduction Plan Item` ppi
            ON  ppi.item_code = soi.item_code
            AND (
                ppi.sales_order = soi.parent
                OR ppi.parent = ppr.parent
            )
            AND (
                ppi.custom_job_number = soi.custom_job_number
                OR IFNULL(ppi.custom_job_number, '') = ''
            )
        LEFT JOIN `tabWork Order` wo
            ON  wo.production_plan      = ppi.parent
            AND wo.production_plan_item = ppi.name
            AND wo.docstatus != 2
        LEFT JOIN (
            SELECT
                production_plan_item,
                MAX(name) AS name,
                MAX(production_item) AS production_item
            FROM `tabProduction Plan Sub Assembly Item`
            GROUP BY production_plan_item
        ) ppsa ON ppsa.production_plan_item = ppi.name
        LEFT JOIN (
            SELECT
                production_plan,
                production_plan_sub_assembly_item,
                MAX(name)                              AS name,
                MAX(custom_moulding_completed_date)     AS custom_moulding_completed_date,
                MAX(custom_mounlding_press_mc)          AS custom_mounlding_press_mc,
                MAX(custom_oven_no)                     AS custom_oven_no,
                MAX(custom_challan_no)                  AS custom_challan_no,
                MAX(custom_fg_material_receipt_date)    AS custom_fg_material_receipt_date,
                MAX(custom_sub_work_order_type) AS custom_sub_work_order_type
            FROM `tabWork Order`
            WHERE docstatus != 2
            GROUP BY production_plan, production_plan_sub_assembly_item
        ) wo2 ON wo2.production_plan                   = ppi.parent
             AND wo2.production_plan_sub_assembly_item = ppsa.name
        {process_joins}
        LEFT JOIN `tabProduction Plan` pp ON pp.name = ppi.parent
        WHERE
            so.docstatus = 1
            {conditions}
    """.format(
        sint_select=sint_select,
        str_select=str_select,
        mold_select=mold_select,
        lathe_select=lathe_select,
        cnc_select=cnc_select,
        vnc_select=vnc_select,
        process_joins=process_joins,
        ppr_join=get_ppr_join(),
        conditions=conditions
    )

    full_sql = """
        {q1}
        ORDER BY
            po_enter_date DESC, production_plan_no, job_no
    """.format(q1=query1)

    data = frappe.db.sql(full_sql, values, as_dict=1)

    finish_stock_map = get_finish_stock_map([r.get("soi_name") for r in data])
    for row in data:
        docs = finish_stock_map.get(row.get("soi_name"))
        if docs and not row.get("work_order_id"):
            row["work_order_id"] = ", ".join(docs["ids"].values())
            row["work_order_doctype"] = next(iter(docs["ids"]))
            row["production_plan_no"] = None
            type_map = {"Finish Stock": "Finish Stock", "Out Source Process": "Out Source"}
            row["sub_work_order_type"] = ", ".join(type_map[d] for d in docs["ids"])
            row["work_order_qty"] = docs["qty"]
            if "Finish Stock" in docs["ids"]:
                row["work_order_status"] = "Under Quality Inspection"
            elif docs["stores"]:
                row["work_order_status"] = docs["stores"]
        else:
            row["work_order_doctype"] = "Work Order"
            sf, cic = row.get("sf_status"), row.get("cic_status")
            if sf and sf != "Completed":
                row["work_order_status"] = "SF " + sf
            elif cic:
                row["work_order_status"] = "CIC " + cic
            elif sf:
                row["work_order_status"] = "SF " + sf

    for row in data:
        row["moulding_qty"] = abs((row.get("finish_stock_qty") or 0) - (row.get("order_qty") or 0))

        inspected = flt(row.get("quantity_inspected"))
        rejected = flt(row.get("final_qty_rejected"))
        rate = flt(row.get("rate_per_piece"))

        row["percent_rejection"] = (rejected / inspected * 100) if inspected else 0

        row["cost_of_rejection"] = rejected * rate

    seen = set()
    deduped_data = []
    for row in data:
        wo_id = row.get("work_order_id")
        if wo_id:
            key = ("WO", wo_id, row.get("soi_name"))
        else:
            key = ("SO", row.get("soi_name"))
        if key not in seen:
            seen.add(key)
            deduped_data.append(row)

    return deduped_data

STATUS_COLORS = {
    "Material Transfer Completed": ("E9DDFB", "5B2AA8"),  
    "Completed": ("D5F0DD", "16794C"),
    "In Process": ("FFF1B8", "8A6100"),
    "Transfer Pending": ("FFE2C7", "B4540A"),
    "Not Started": ("FFE2C7", "B4540A"),
    "Draft": ("FFDADA", "B52A2A"),
    "Work Order Created": ("D9E8FF", "1D5FBF"),
    "Under Quality Inspection": ("DDF3FF", "0B6E99"),
    "Production Plan Not Created": ("FCE0EF", "A8326E"),
    "Work Order Not Created": ("D3F4F7", "0A7380"),
}


def get_status_color(status):
    for ending, colors in STATUS_COLORS.items():
        if status.endswith(ending):
            return colors
    if status.startswith(("SF ", "CIC ")):
        return "EBEEF0", "505A62"  
    return "E9DDFB", "5B2AA8"     