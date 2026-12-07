import frappe
from frappe import _, bold
from frappe.utils import get_link_to_form, flt
from erpnext.manufacturing.doctype.job_card.job_card import JobCard as ERPNextJobCard


class CustomJobCard(ERPNextJobCard):

    def validate(self):
        super().validate()
        self.set_customer_and_po_from_work_order()

    def set_customer_and_po_from_work_order(self):
        if not self.work_order:
            return

        job_number_row = frappe.get_all(
            "Job Number CT",
            filters={"parent": self.work_order, "parenttype": "Work Order"},
            fields=["sales_orders"],
            order_by="idx asc",
            limit=1,
        )

        if not job_number_row or not job_number_row[0].sales_orders:
            return

        sales_order = job_number_row[0].sales_orders

        so_data = frappe.db.get_value(
            "Sales Order", sales_order, ["customer", "po_no"], as_dict=True
        )

        if so_data:
            self.custom_customer = so_data.customer
            self.custom_po_no = so_data.po_no

    def validate_job_card(self):
        if self.work_order and frappe.get_cached_value("Work Order", self.work_order, "status") == "Stopped":
            frappe.throw(
                _("Transaction not allowed against stopped Work Order {0}").format(
                    get_link_to_form("Work Order", self.work_order)
                )
            )

        if frappe.db.get_single_value("Manufacturing Settings", "enforce_time_logs"):
            for row in self.time_logs or []:
                if not row.from_time or not row.to_time:
                    frappe.throw(
                        _("Row #{0}: From Time and To Time fields are required").format(row.idx),
                    )

        precision = self.precision("total_completed_qty")
        total_completed_qty = flt(
            flt(self.total_completed_qty, precision) + flt(self.process_loss_qty, precision)
        )

        if self.for_quantity and flt(total_completed_qty, precision) != flt(self.for_quantity, precision):
            frappe.throw(
                _("The {0} ({1}) must be equal to {2} ({3})").format(
                    bold(_("Total Completed Qty")),
                    bold(flt(total_completed_qty, precision)),
                    bold(_("Qty to Manufacture")),
                    bold(self.for_quantity),
                )
            )


from erpnext.stock.doctype.stock_entry.stock_entry import StockEntry

class CustomStockEntry(StockEntry):
    def validate_raw_materials_exists(self):
        if self.purpose == "Manufacture" and self.work_order:
            item, sub_type = frappe.db.get_value(
                "Work Order", self.work_order, ["production_item", "custom_sub_work_order_type"]
            )
            if (item and item.startswith("CIC")) or sub_type == "Stock Bush Process":
                return
        super().validate_raw_materials_exists()

from frappe import _
from erpnext.manufacturing.doctype.production_plan.production_plan import ProductionPlan, sales_order_query

class CustomProductionPlan(ProductionPlan):
    @frappe.whitelist()
    def validate_sales_orders(self, sales_order=None):
        pass

    def validate(self):
        super().validate()
        self.set_job_details_on_po_items()

    def set_job_details_on_po_items(self):
        refs = self.get("prod_plan_references") or []

        for row in self.get("po_items") or []:
            so_items = []
            if self.get("combine_items") and refs:
                so_items = [r.sales_order_item for r in refs
                            if r.item_reference == row.sales_order_item and r.sales_order_item]
            if not so_items and row.get("sales_order_item"):
                so_items = [row.sales_order_item]
            if not so_items:
                continue

            data = {d.name: d for d in frappe.get_all(
                "Sales Order Item",
                filters={"name": ["in", so_items]},
                fields=["name", "custom_job_number", "custom_pos_no"],
            )}

            jobs = [data[n].custom_job_number for n in so_items if n in data and data[n].custom_job_number]
            pos = [data[n].custom_pos_no for n in so_items if n in data and data[n].custom_pos_no]

            row.custom_job_number = ", ".join(jobs)  
            row.custom_pos_no = ", ".join(pos)        