# Copyright (c) 2026, Trupti Ninghot and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now_datetime

from erpnext.manufacturing.doctype.work_order.work_order import get_item_details

TARGET_WAREHOUSE = "Under Quality Inspection - FEPL"


class OutSourceProcess(Document):
	# ---------- Step 1: Get Sales Orders ----------
	@frappe.whitelist()
	def get_open_sales_orders(self):
		if not self.item_to_transfer:
			frappe.throw(_("Please select Item To Transfer first"))

		so = frappe.qb.DocType("Sales Order")
		so_item = frappe.qb.DocType("Sales Order Item")

		query = (
			frappe.qb.from_(so)
			.from_(so_item)
			.select(
				so.name,
				so.transaction_date,
				so.customer,
				so.base_grand_total,
				so_item.name.as_("so_item_name"),
				so_item.qty,
				so_item.work_order_qty,
				so_item.delivered_qty,
				so_item.conversion_factor,
			)
			.distinct()
			.where(
				(so_item.parent == so.name)
				& (so.docstatus == 1)
				& (so.status.notin(["Stopped", "Closed"]))
				& (so_item.item_code == self.item_to_transfer)
				& (so_item.qty > so_item.production_plan_qty)
			)
		)
		if self.get("company"):
			query = query.where(so.company == self.company)

		used = _get_used_qty_by_so_item()

		open_so = {}
		for d in query.run(as_dict=True):
			if d.name not in open_so and _pending_qty(d, used, d.so_item_name) > 0:
				open_so[d.name] = d

		self.set("sales_orders", [])
		for d in open_so.values():
			self.append(
				"sales_orders",
				{
					"sales_order": d.name,
					"sales_order_date": d.transaction_date,
					"customer": d.customer,
					"grand_total": d.base_grand_total,
				},
			)

		if not open_so:
			frappe.msgprint(_("Sales orders are not available for production"))

	# ---------- Step 2: Get Finished Goods for Manufacture ----------
	@frappe.whitelist()
	def get_finished_goods(self):
		self.set("po_items", [])
		self.set("prod_plan_references", [])

		so_list = [d.sales_order for d in self.get("sales_orders") if d.sales_order]
		if not so_list:
			frappe.throw(_("Please fill the Sales Orders table"), title=_("Sales Orders Required"))

		so_item = frappe.qb.DocType("Sales Order Item")
		items = (
			frappe.qb.from_(so_item)
			.select(
				so_item.parent,
				so_item.item_code,
				so_item.warehouse,
				so_item.qty,
				so_item.work_order_qty,
				so_item.delivered_qty,
				so_item.conversion_factor,
				so_item.description,
				so_item.name,
				so_item.bom_no,
			)
			.distinct()
			.where(
				(so_item.parent.isin(so_list))
				& (so_item.docstatus == 1)
				& (so_item.qty > so_item.work_order_qty)
				& (so_item.item_code == self.item_to_transfer)
			)
		).run(as_dict=True)

		used = _get_used_qty_by_so_item()
		for d in items:
			d.pending_qty = _pending_qty(d, used, d.name)

		self.add_items(items)
		self.calculate_total_planned_qty()

		if not self.po_items:
			used_rows = ["{0}: {1}".format(d.parent, flt(used[d.name])) for d in items if used.get(d.name)]
			if used_rows:
				message = _("No pending items. Qty already used in submitted Out Source Process for: {0}").format(
					", ".join(used_rows)
				)
			else:
				message = _("No pending Sales Order items found for item {0}").format(self.item_to_transfer)
			frappe.msgprint(message, title=_("Nothing to fetch"))

	@frappe.whitelist()
	def combine_so_items(self):
		if not (self.consolidate_sales_order_items and self.po_items):
			self.get_finished_goods()
			return

		items = [
			frappe._dict(
				parent=row.sales_order,
				item_code=row.item_code,
				warehouse=row.warehouse,
				qty=row.planned_qty,
				pending_qty=row.planned_qty,
				conversion_factor=1.0,
				description=row.description,
				bom_no=row.bom_no,
				name=row.sales_order_item,
			)
			for row in self.po_items
		]
		self.set("po_items", [])
		self.set("prod_plan_references", [])
		self.add_items(items)

	def add_items(self, items):
		refs = {}
		for data in items:
			if not data.pending_qty:
				continue

			item_details = get_item_details(data.item_code, throw=False)
			bom_no = data.bom_no or (item_details and item_details.get("bom_no")) or ""

			if self.consolidate_sales_order_items:
				so_detail = {"sales_order": data.parent, "sales_order_item": data.name, "qty": data.pending_qty}
				if bom_no in refs:
					refs[bom_no]["so_details"].append(so_detail)
					refs[bom_no]["qty"] += data.pending_qty
					continue
				refs[bom_no] = {"qty": data.pending_qty, "po_item_ref": data.name, "so_details": [so_detail]}

			pi = self.append(
				"po_items",
				{
					"item_code": data.item_code,
					"description": data.description or (item_details and item_details.description),
					"stock_uom": (item_details and item_details.stock_uom) or "",
					"bom_no": bom_no,
					"planned_qty": flt(data.qty),
					"pending_qty": data.pending_qty,
					"planned_start_date": now_datetime(),
				},
			)
			pi._set_defaults()
			pi.sales_order = data.parent
			pi.sales_order_item = data.name
			self.set_job_details(pi, [data.name])

		if not refs:
			return

		for po_item in self.po_items:
			ref = refs[po_item.bom_no]
			po_item.planned_qty = ref["qty"]
			po_item.pending_qty = ref["qty"]
			po_item.sales_order = ""
			self.set_job_details(po_item, [d["sales_order_item"] for d in ref["so_details"]])

		if not self.meta.get_field("prod_plan_references"):
			frappe.msgprint(
				_("Field 'prod_plan_references' is missing in Out Source Process doctype, so Sales Order references were not saved."),
				alert=True,
			)
			return

		for ref in refs.values():
			for so_detail in ref["so_details"]:
				self.append(
					"prod_plan_references",
					{
						"item_reference": ref["po_item_ref"],
						"sales_order": so_detail["sales_order"],
						"sales_order_item": so_detail["sales_order_item"],
						"qty": so_detail["qty"],
					},
				)

	def set_job_details(self, row, so_item_names):
		job_numbers, pos_nos = [], []
		for name in so_item_names:
			values = name and frappe.db.get_value(
				"Sales Order Item", name, ["custom_job_number", "custom_pos_no"], as_dict=True
			)
			if not values:
				continue
			if values.custom_job_number and values.custom_job_number not in job_numbers:
				job_numbers.append(values.custom_job_number)
			if values.custom_pos_no and values.custom_pos_no not in pos_nos:
				pos_nos.append(values.custom_pos_no)

		row.custom_job_number = ", ".join(job_numbers)
		row.custom_pos_no = ", ".join(pos_nos)

	def calculate_total_planned_qty(self):
		self.total_planned_qty = sum(flt(d.planned_qty) for d in self.po_items)

	def set_pending_qty(self):
		used = _get_used_qty_by_so_item()
		for row in self.po_items:
			if row.sales_order:
				names = [row.sales_order_item]
			else:
				names = [d.sales_order_item for d in self.get("prod_plan_references")
					if d.item_reference == row.sales_order_item]
			if not any(names):
				continue

			row.pending_qty = sum(
				_pending_qty(frappe._dict(qty=frappe.db.get_value("Sales Order Item", n, "qty")), used, n)
				for n in names
			)

	def onload(self):
		self.set_pending_qty()

	def validate(self):
		for row in self.po_items:
			row.produced_qty = flt(self.produced_qty) 
			row.custom_batch_no = _batch_text(row) if row.warehouse else ""
		self.set_pending_qty()

	def on_submit(self):
		self.make_material_transfer()
		self.make_work_orders()
		_refresh_pending_qty(self.name)
		self.set_pending_qty()

	def on_cancel(self):
		self.cancel_material_transfer()
		self.cancel_work_orders()

	def make_material_transfer(self):
		rows = [d for d in self.po_items if flt(d.produced_qty) > 0]
		if not rows:
			frappe.throw(_("No items with quantity found in PO Items to transfer"))

		for row in rows:
			if not row.warehouse or not row.custom_target_store:
				frappe.throw(
					_("Row #{0}: Please set Warehouse and Target Store for item {1}").format(row.idx, row.item_code)
				)

		source_rows = []
		se = frappe.new_doc("Stock Entry")
		se.stock_entry_type = "Material Transfer"
		se.purpose = "Material Transfer"
		se.company = frappe.db.get_value("Warehouse", rows[0].warehouse, "company")
		se.custom_out_source_process = self.name
		se.remarks = _("Auto-created from Out Source Process {0}").format(self.name)

		for row in rows:
			allocation = _get_row_allocation(row)
			frappe.db.set_value(
				"Production Plan Item",
				row.name,
				"custom_batch_no",
				_format_batches(row, allocation),
				update_modified=False,
			)
			for item_code, uom, batch_no, qty in allocation:
				source_rows.append(row)
				se.append(
					"items",
					{
						"item_code": item_code,
						"qty": qty,
						"uom": uom,
						"stock_uom": uom,
						"conversion_factor": 1,
						"s_warehouse": row.warehouse,
						"t_warehouse": row.custom_target_store,
						"sales_order": row.sales_order or None,
						"batch_no": batch_no,
						"use_serial_batch_fields": 1 if batch_no else 0,
					},
				)

		se.set_missing_values()
		se.insert()
		se.submit()
		_refresh_pending_qty(self.name)
		self.make_quality_inspections(se, source_rows)

		if self.meta.get_field("stock_entry"):
			self.db_set("stock_entry", se.name)

		frappe.msgprint(
			_("Stock Entry {0} created").format(frappe.utils.get_link_to_form("Stock Entry", se.name)),
			alert=True,
		)

	def make_quality_inspections(self, se, source_rows):
		customers = ", ".join(dict.fromkeys(d.customer for d in self.get("sales_orders") if d.customer))
		qi_names = []

		for se_row, row in zip(se.items, source_rows):
			if row.get("custom_target_store") != TARGET_WAREHOUSE:
				continue

			qi = frappe.new_doc("Quality Inspection")
			qi.company = se.company
			qi.report_date = se.posting_date
			qi.inspection_type = "In Process"
			qi.status = "Accepted"
			qi.reference_type = "Stock Entry"
			qi.reference_name = se.name
			qi.child_row_reference = se_row.name
			qi.item_code = se_row.item_code
			qi.sample_size = 1
			qi.inspected_by = frappe.session.user
			qi.remarks = _("Auto-created from Out Source Process {0}").format(self.name)

			optional_values = {
				"batch_no": se_row.get("batch_no"),
				"custom_out_source_process": self.name,
				"custom_qty_transfer_to_quality": flt(se_row.qty),
				"custom_received_qty": flt(se_row.qty),
				"custom_accepted_qty": flt(se_row.qty),
				"custom_job_no": row.get("custom_job_number"),
				"custom_customer_name": customers,
				"custom_drawing_no": self.get("drawing_no"),
				"custom_planned_qty": flt(row.planned_qty),
				"custom_pending_qty": flt(frappe.db.get_value("Production Plan Item", row.name, "pending_qty")),
			}
			for fieldname, value in optional_values.items():
				if value and qi.meta.get_field(fieldname):
					qi.set(fieldname, value)

			qi.insert()
			qi_names.append(qi.name)

		if qi_names:
			frappe.msgprint(
				_("Quality Inspection {0} created").format(
					", ".join(frappe.utils.get_link_to_form("Quality Inspection", n) for n in qi_names)
				),
				alert=True,
			)
	def make_work_orders(self):
		from erpnext.manufacturing.doctype.work_order.work_order import get_default_warehouse

		defaults = get_default_warehouse()
		wo_names = []

		for row in self.po_items:
			if flt(self.get("transfer_qty")) <= 0 or not row.get("bom_no"):
				continue

			wo = frappe.new_doc("Work Order")
			wo.production_item = row.item_code
			wo.bom_no = row.bom_no
			wo.qty = flt(self.get("transfer_qty"))
			wo.stock_uom = row.stock_uom
			wo.description = row.description
			wo.company = frappe.db.get_value("Warehouse", row.warehouse, "company")
			wo.source_warehouse = row.custom_target_store
			wo.fg_warehouse = "Machining Store – FEPL"
			if defaults.get("wip_warehouse"):
				wo.wip_warehouse = defaults.get("wip_warehouse")
			if row.sales_order:
				wo.sales_order = row.sales_order
				wo.sales_order_item = row.sales_order_item
			if wo.meta.get_field("custom_out_source_process"):
				wo.custom_out_source_process = self.name

			wo.set_work_order_operations()
			wo.set_required_items()
			for item in wo.required_items:
				item.source_warehouse = row.custom_target_store
				item.custom_batch_display = row.custom_batch_no
			if row.sales_order or row.custom_job_number:
				wo.append(
					"custom_job_number",
					{"sales_orders": row.sales_order, "job_number": row.custom_job_number},
				)
			wo.insert()
			wo_names.append(wo.name)

		if wo_names:
			frappe.msgprint(
				_("Work Order {0} created").format(
					", ".join(frappe.utils.get_link_to_form("Work Order", n) for n in wo_names)
				),
				alert=True,
			)

	def cancel_work_orders(self):
		if not frappe.get_meta("Work Order").has_field("custom_out_source_process"):
			return

		for wo in frappe.get_all(
			"Work Order",
			filters={"custom_out_source_process": self.name, "docstatus": ("<", 2)},
			fields=["name", "docstatus"],
		):
			if wo.docstatus == 1:
				frappe.get_doc("Work Order", wo.name).cancel()
			else:
				frappe.delete_doc("Work Order", wo.name)

	def cancel_material_transfer(self):
		if frappe.get_meta("Quality Inspection").has_field("custom_out_source_process"):
			for qi in frappe.get_all(
				"Quality Inspection",
				filters={"custom_out_source_process": self.name, "docstatus": ("<", 2)},
				fields=["name", "docstatus"],
			):
				if qi.docstatus == 1:
					frappe.get_doc("Quality Inspection", qi.name).cancel()
				else:
					frappe.delete_doc("Quality Inspection", qi.name)

		for se in frappe.get_all(
			"Stock Entry", filters={"custom_out_source_process": self.name, "docstatus": 1}, pluck="name"
		):
			frappe.get_doc("Stock Entry", se).cancel()


def _pending_qty(row, used, so_item_name):
	return max(flt(row.qty) - used.get(so_item_name, 0), 0)

def _get_used_qty_by_so_item():
	used = {}
	fs = frappe.qb.DocType("Out Source Process")
	pi = frappe.qb.DocType("Production Plan Item")
	rows = (
		frappe.qb.from_(pi)
		.join(fs)
		.on(pi.parent == fs.name)
		.select(pi.parent, pi.sales_order, pi.sales_order_item, fs.transfer_qty)
		.where((fs.docstatus == 1) & (pi.parenttype == "Out Source Process"))
	).run(as_dict=True)

	for r in rows:
		remaining = flt(r.transfer_qty)
		if r.sales_order:
			used[r.sales_order_item] = used.get(r.sales_order_item, 0) + remaining
			continue

		for ref in frappe.get_all(
			"Production Plan Item Reference",
			filters={"parent": r.parent, "parenttype": "Out Source Process", "item_reference": r.sales_order_item},
			fields=["sales_order_item", "qty"],
			order_by="idx",
		):
			take = min(remaining, flt(ref.qty))
			used[ref.sales_order_item] = used.get(ref.sales_order_item, 0) + take
			remaining -= take

	return used

def _get_fifo_batches(item_code, warehouse, qty, strict=True):
	if not frappe.db.get_value("Item", item_code, "has_batch_no"):
		return []

	try:
		from erpnext.stock.serial_batch_bundle import get_auto_batch_nos

		batches = get_auto_batch_nos(frappe._dict(item_code=item_code, warehouse=warehouse))
	except ImportError:
		from erpnext.stock.doctype.batch.batch import get_batch_qty

		batches = get_batch_qty(item_code=item_code, warehouse=warehouse)

	available = [frappe._dict(batch_no=b.get("batch_no"), qty=b.get("qty")) for b in batches if flt(b.get("qty")) > 0]
	order = {
		d.name: (d.manufacturing_date or d.creation.date(), d.creation)
		for d in frappe.get_all(
			"Batch",
			filters={"name": ("in", [b.batch_no for b in available])},
			fields=["name", "manufacturing_date", "creation"],
		)
	}
	available.sort(key=lambda b: order.get(b.batch_no, (None, None)))

	allocation, remaining = [], flt(qty)
	for b in available:
		take = min(remaining, flt(b.qty))
		allocation.append((b.batch_no, take))
		remaining -= take
		if remaining <= 0:
			break

	if remaining > 0 and strict:
		frappe.throw(
			_("Item {0}: only {1} qty available in batches of {2}, required {3}").format(
				item_code, flt(qty) - remaining, warehouse, qty
			)
		)
	return allocation

def _get_transfer_lines(row):
	if not row.get("bom_no"):
		return [(row.item_code, flt(row.produced_qty), row.stock_uom)]

	qty = flt(row.parent_doc.get("transfer_qty"))
	lines = {}
	for d in frappe.get_cached_doc("BOM", row.bom_no).items:
		if not d.bom_no:
			continue
		for sub in frappe.get_cached_doc("BOM", d.bom_no).items:
			lines[sub.item_code] = (sub.item_code, qty, sub.stock_uom)
	if not lines:
		for d in frappe.get_cached_doc("BOM", row.bom_no).items:
			lines[d.item_code] = (d.item_code, qty, d.stock_uom)
	return list(lines.values())


def _get_row_allocation(row, strict=True):
	allocation = []
	for item_code, qty, uom in _get_transfer_lines(row):
		batches = _get_fifo_batches(item_code, row.warehouse, qty, strict) or [(None, qty)]
		for batch_no, batch_qty in batches:
			allocation.append((item_code, uom, batch_no, batch_qty))
	return allocation


def _format_batches(row, allocation):
	batch_nos = dict.fromkeys(batch_no for item_code, uom, batch_no, qty in allocation if batch_no)
	return ", ".join(batch_nos)


def _batch_text(row):
	return _format_batches(row, _get_row_allocation(row, strict=False))


def _refresh_pending_qty(out_source_process):
	used = _get_used_qty_by_so_item()
	rows = frappe.get_all(
		"Production Plan Item",
		filters={"parent": out_source_process, "parenttype": "Out Source Process"},
		fields=["name", "sales_order", "sales_order_item"],
	)
	for r in rows:
		so_item_names = [r.sales_order_item]
		if not r.sales_order:
			so_item_names = frappe.get_all(
				"Production Plan Item Reference",
				filters={
					"parent": out_source_process,
					"parenttype": "Out Source Process",
					"item_reference": r.sales_order_item,
				},
				pluck="sales_order_item",
			)

		pending = 0
		for name in so_item_names:
			d = frappe.db.get_value(
				"Sales Order Item",
				name,
				["qty", "work_order_qty", "delivered_qty", "conversion_factor"],
				as_dict=True,
			)
			if d:
				pending += _pending_qty(d, used, name)

		frappe.db.set_value("Production Plan Item", r.name, "pending_qty", pending, update_modified=False)