import frappe
from frappe.utils import flt
from erpnext.buying.doctype.purchase_order.purchase_order import (
	make_purchase_receipt as standard_make_purchase_receipt,
)

@frappe.whitelist()
def make_purchase_receipt(source_name, target_doc=None, args=None):
	doc = standard_make_purchase_receipt(source_name, target_doc, args)

	for row in doc.get("items"):
		if row.get("purchase_order_item") and not flt(row.get("custom_inwarded_qty")):
			row.custom_inwarded_qty = row.qty

	return doc