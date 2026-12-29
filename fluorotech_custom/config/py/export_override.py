from io import BytesIO

import frappe
from frappe.desk.query_report import export_query as standard_export_query
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

from fluorotech_custom.fluorotech.report.tracking_report.tracking_report import get_status_color


@frappe.whitelist()
def export_query():
    is_ours = (frappe.form_dict.get("report_name") == "Tracking Report"
               and frappe.form_dict.get("file_format_type") == "Excel")
    standard_export_query()
    if not is_ours or not frappe.response.get("filecontent"):
        return

    wb = load_workbook(BytesIO(frappe.response["filecontent"]))
    status_col = None
    for row in wb.active.iter_rows():
        if status_col is None: 
            status_col = next((i for i, c in enumerate(row) if c.value == "Status"), None)
        elif row[status_col].value:
            bg, fg = get_status_color(str(row[status_col].value))
            row[status_col].fill = PatternFill("solid", fgColor=bg)
            row[status_col].font = Font(color=fg, bold=True)

    output = BytesIO()
    wb.save(output)
    frappe.response["filecontent"] = output.getvalue()