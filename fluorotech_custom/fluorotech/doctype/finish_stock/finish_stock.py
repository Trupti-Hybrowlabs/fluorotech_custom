# Copyright (c) 2026, Trupti Ninghot and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now_datetime

from erpnext.manufacturing.doctype.work_order.work_order import get_item_details

SOURCE_WAREHOUSE = "Finish Stock Store – FEPL"
TARGET_WAREHOUSE = "Under Quality Inspection - FEPL"
REJECTION_WAREHOUSE = "Finish Stock Rejection Store  - FEPL"
FINISHED_GOODS_WAREHOUSE = "Finished Goods - FEPL"


class FinishStock(Document):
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
				message = _("No pending items. Qty already used in submitted Finish Stock for: {0}").format(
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
					"warehouse": SOURCE_WAREHOUSE,
					"item_code": data.item_code,
					"description": data.description or (item_details and item_details.description),
					"stock_uom": (item_details and item_details.stock_uom) or "",
					"bom_no": bom_no,
					"planned_qty": data.pending_qty,
					"pending_qty": _get_store_qty(data.item_code),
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
			po_item.sales_order = ""
			self.set_job_details(po_item, [d["sales_order_item"] for d in ref["so_details"]])

		if not self.meta.get_field("prod_plan_references"):
			frappe.msgprint(
				_("Field 'prod_plan_references' is missing in Finish Stock doctype, so Sales Order references were not saved."),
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

	def on_submit(self):
		self.make_material_transfer()
		_refresh_pending_qty(self.name)

	def on_cancel(self):
		self.cancel_material_transfer()

	def make_material_transfer(self):
		for warehouse in (SOURCE_WAREHOUSE, TARGET_WAREHOUSE):
			if not frappe.db.exists("Warehouse", warehouse):
				frappe.throw(_("Warehouse {0} does not exist").format(frappe.bold(warehouse)))

		rows = [d for d in self.po_items if flt(d.planned_qty) > 0]
		if not rows:
			frappe.throw(_("No items with quantity found in PO Items to transfer"))

		se = frappe.new_doc("Stock Entry")
		se.stock_entry_type = "Material Transfer"
		se.purpose = "Material Transfer"
		se.company = frappe.db.get_value("Warehouse", SOURCE_WAREHOUSE, "company")
		se.from_warehouse = SOURCE_WAREHOUSE
		se.to_warehouse = TARGET_WAREHOUSE
		se.custom_finish_stock = self.name
		se.remarks = _("Auto-created from Finish Stock {0}").format(self.name)

		for row in rows:
			se.append(
				"items",
				{
					"item_code": row.item_code,
					"qty": flt(row.planned_qty),
					"uom": row.stock_uom,
					"stock_uom": row.stock_uom,
					"conversion_factor": 1,
					"s_warehouse": SOURCE_WAREHOUSE,
					"t_warehouse": TARGET_WAREHOUSE,
					"sales_order": row.sales_order or None,
				},
			)

		se.set_missing_values()
		se.insert()
		se.submit()

		self.make_quality_inspections(se, rows)

		if self.meta.get_field("stock_entry"):
			self.db_set("stock_entry", se.name)

		frappe.msgprint(
			_("Stock Entry {0} created").format(frappe.utils.get_link_to_form("Stock Entry", se.name)),
			alert=True,
		)

	def make_quality_inspections(self, se, rows):
		customers = ", ".join(dict.fromkeys(d.customer for d in self.get("sales_orders") if d.customer))
		qi_names = []

		for se_row, fs_row in zip(se.items, rows):
			qi = frappe.new_doc("Quality Inspection")
			qi.company = se.company
			qi.report_date = se.posting_date
			qi.inspection_type = "In Process"
			qi.status = "Accepted"
			qi.reference_type = "Stock Entry"
			qi.reference_name = se.name
			qi.child_row_reference = se_row.name
			qi.custom_finish_stock = self.name
			qi.item_code = se_row.item_code
			qi.sample_size = 1
			qi.inspected_by = frappe.session.user
			qi.remarks = _("Auto-created from Finish Stock {0}").format(self.name)

			optional_values = {
				"custom_transfer_warehouse": FINISHED_GOODS_WAREHOUSE,
				"custom_qty_transfer_to_quality": flt(se_row.qty),
				"custom_received_qty": flt(se_row.qty),
				"custom_accepted_qty": flt(se_row.qty),
				"custom_job_no": fs_row.get("custom_job_number"),
				"custom_customer_name": customers,
				"custom_drawing_no": self.get("drawing_no"),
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

	def cancel_material_transfer(self):
		for qi in frappe.get_all(
			"Quality Inspection",
			filters={"custom_finish_stock": self.name, "docstatus": ("<", 2)},
			fields=["name", "docstatus"],
		):
			if qi.docstatus == 1:
				frappe.get_doc("Quality Inspection", qi.name).cancel()
			else:
				frappe.delete_doc("Quality Inspection", qi.name)

		for se in frappe.get_all(
			"Stock Entry", filters={"custom_finish_stock": self.name, "docstatus": 1}, pluck="name"
		):
			frappe.get_doc("Stock Entry", se).cancel()


def _pending_qty(row, used, so_item_name):
	pending = (flt(row.qty) - max(flt(row.work_order_qty), flt(row.delivered_qty), 0)) * (
		flt(row.conversion_factor) or 1
	)
	return max(pending - used.get(so_item_name, 0), 0)


def _get_used_qty_by_so_item():
	used = {}
	try:
		fs = frappe.qb.DocType("Finish Stock")

		pi = frappe.qb.DocType("Production Plan Item")
		rows = (
			frappe.qb.from_(pi)
			.join(fs)
			.on(pi.parent == fs.name)
			.select(pi.sales_order, pi.sales_order_item, pi.planned_qty)
			.where((fs.docstatus == 1) & (pi.parenttype == "Finish Stock"))
		).run(as_dict=True)
		for r in rows:
			if r.sales_order and r.sales_order_item:
				used[r.sales_order_item] = used.get(r.sales_order_item, 0) + flt(r.planned_qty)

		if frappe.get_meta("Finish Stock").get_field("prod_plan_references"):
			ref = frappe.qb.DocType("Production Plan Item Reference")
			refs = (
				frappe.qb.from_(ref)
				.join(fs)
				.on(ref.parent == fs.name)
				.select(ref.sales_order_item, ref.qty)
				.where((fs.docstatus == 1) & (ref.parenttype == "Finish Stock"))
			).run(as_dict=True)
			for r in refs:
				if r.sales_order_item:
					used[r.sales_order_item] = used.get(r.sales_order_item, 0) + flt(r.qty)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Finish Stock used qty check failed")
		return {}

	return used


def _get_store_qty(item_code):
	return flt(
		frappe.db.get_value("Bin", {"item_code": item_code, "warehouse": SOURCE_WAREHOUSE}, "actual_qty")
	)


def _refresh_pending_qty(finish_stock):
	rows = frappe.get_all(
		"Production Plan Item",
		filters={"parent": finish_stock, "parenttype": "Finish Stock"},
		fields=["name", "item_code"],
	)
	for r in rows:
		frappe.db.set_value(
			"Production Plan Item", r.name, "pending_qty", _get_store_qty(r.item_code), update_modified=False
		)


def on_quality_inspection_submit(doc, method=None):
	if not doc.get("custom_finish_stock"):
		return

	_update_produced_qty(doc)
	_recreate_after_rejection(doc)

	if flt(doc.get("custom_rejection_qty")) > 0:
		_make_transfer(
			doc.item_code,
			flt(doc.get("custom_rejection_qty")),
			SOURCE_WAREHOUSE,
			_get_rejection_warehouse(),
			_("Rejected qty from Quality Inspection {0} (Finish Stock {1})").format(
				doc.name, doc.custom_finish_stock
			),
			_("Rejected qty Stock Entry {0} created"),
		)

	_make_transfer(
		doc.item_code,
		flt(doc.get("custom_accepted_qty")),
		TARGET_WAREHOUSE,
		FINISHED_GOODS_WAREHOUSE,
		_("Accepted qty from Quality Inspection {0} (Finish Stock {1})").format(doc.name, doc.custom_finish_stock),
		_("Accepted qty Stock Entry {0} created"),
	)
	_refresh_pending_qty(doc.custom_finish_stock)


def _update_produced_qty(doc):
	fs = frappe.get_doc("Finish Stock", doc.custom_finish_stock)
	rows = [r for r in fs.po_items if r.item_code == doc.item_code]
	if not rows:
		return

	row = rows[0]
	if len(rows) > 1:
		idx = frappe.db.get_value("Stock Entry Detail", doc.get("child_row_reference"), "idx")
		if idx and 0 < idx <= len(fs.po_items):
			row = fs.po_items[idx - 1]

	frappe.db.set_value(
		"Production Plan Item", row.name, "custom_transfer_qty", flt(doc.get("custom_accepted_qty")), update_modified=False
	)


def _get_rejection_warehouse():
	if frappe.db.exists("Warehouse", REJECTION_WAREHOUSE):
		return REJECTION_WAREHOUSE

	name = frappe.db.get_value("Warehouse", {"name": ["like", "Finish Stock Rejection Store%FEPL"]}, "name")
	if not name:
		frappe.throw(_("Rejection warehouse {0} not found").format(frappe.bold(REJECTION_WAREHOUSE)))
	return name


def _make_transfer(item_code, qty, from_warehouse, to_warehouse, remarks, message):
	if qty <= 0:
		return

	for warehouse in (from_warehouse, to_warehouse):
		if not frappe.db.exists("Warehouse", warehouse):
			frappe.throw(_("Warehouse {0} does not exist").format(frappe.bold(warehouse)))

	uom = frappe.db.get_value("Item", item_code, "stock_uom")

	se = frappe.new_doc("Stock Entry")
	se.stock_entry_type = "Material Transfer"
	se.purpose = "Material Transfer"
	se.company = frappe.db.get_value("Warehouse", from_warehouse, "company")
	se.from_warehouse = from_warehouse
	se.to_warehouse = to_warehouse
	se.remarks = remarks
	se.append(
		"items",
		{
			"item_code": item_code,
			"qty": qty,
			"uom": uom,
			"stock_uom": uom,
			"conversion_factor": 1,
			"s_warehouse": from_warehouse,
			"t_warehouse": to_warehouse,
		},
	)
	se.set_missing_values()
	se.insert()
	se.submit()

	frappe.msgprint(message.format(frappe.utils.get_link_to_form("Stock Entry", se.name)), alert=True)


def _recreate_after_rejection(doc):
	if flt(doc.get("custom_rejection_qty")) <= 0:
		return

	accepted = flt(doc.get("custom_accepted_qty"))

	old_se_name = frappe.db.get_value(
		"Stock Entry",
		{"custom_finish_stock": doc.custom_finish_stock, "docstatus": 1},
		"name",
		order_by="creation desc",
	)
	if not old_se_name:
		return
	old_se = frappe.get_doc("Stock Entry", old_se_name)

	target = next((r for r in old_se.items if r.name == doc.get("child_row_reference")), None) or next(
		(r for r in old_se.items if r.item_code == doc.item_code), None
	)
	if not target:
		return

	if accepted > flt(target.qty):
		frappe.throw(
			_("Accepted Qty {0} cannot be more than the transferred qty {1}").format(accepted, flt(target.qty))
		)
	if accepted == flt(target.qty):
		return

	new_qty = {r.name: (accepted if r.name == target.name else flt(r.qty)) for r in old_se.items}
	kept_rows = [r for r in old_se.items if new_qty[r.name] > 0]

	old_se.flags.ignore_links = True
	old_se.cancel()

	if not kept_rows:
		frappe.msgprint(
			_("Stock Entry {0} cancelled. Accepted Qty is 0, so no new Stock Entry was created.").format(
				old_se.name
			),
			alert=True,
		)
		return

	se = frappe.new_doc("Stock Entry")
	se.stock_entry_type = "Material Transfer"
	se.purpose = "Material Transfer"
	se.company = old_se.company
	se.from_warehouse = old_se.from_warehouse
	se.to_warehouse = old_se.to_warehouse
	se.custom_finish_stock = doc.custom_finish_stock
	se.remarks = _("Re-created from Finish Stock {0} after Quality Inspection {1}").format(
		doc.custom_finish_stock, doc.name
	)
	for r in kept_rows:
		se.append(
			"items",
			{
				"item_code": r.item_code,
				"qty": new_qty[r.name],
				"uom": r.uom,
				"stock_uom": r.stock_uom,
				"conversion_factor": flt(r.conversion_factor) or 1,
				"s_warehouse": r.s_warehouse,
				"t_warehouse": r.t_warehouse,
				"sales_order": r.get("sales_order") or None,
			},
		)
	se.set_missing_values()
	se.insert()
	se.submit()

	row_map = {old.name: new.name for old, new in zip(kept_rows, se.items)}
	for qi in frappe.get_all(
		"Quality Inspection",
		filters={"reference_type": "Stock Entry", "reference_name": old_se.name, "docstatus": ("<", 2)},
		pluck="name",
	):
		old_ref = frappe.db.get_value("Quality Inspection", qi, "child_row_reference")
		values = {"reference_name": se.name}
		if old_ref in row_map:
			values["child_row_reference"] = row_map[old_ref]
		frappe.db.set_value("Quality Inspection", qi, values, update_modified=False)

	if frappe.get_meta("Finish Stock").has_field("stock_entry"):
		frappe.db.set_value("Finish Stock", doc.custom_finish_stock, "stock_entry", se.name, update_modified=False)

	frappe.msgprint(
		_("Stock Entry {0} cancelled and {1} created with accepted qty").format(
			old_se.name, frappe.utils.get_link_to_form("Stock Entry", se.name)
		),
		alert=True,
	)