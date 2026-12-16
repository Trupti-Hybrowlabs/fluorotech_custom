frappe.ui.form.on("Purchase Receipt", {
	supplier: function (frm) {
		if (
			frm.doc.supplier &&
			frm.doc.docstatus === 0 &&
			!frm.doc.is_return &&
			frm.doc.status != "Closed"
		) {
			setTimeout(() => {
				if (frm.doc.supplier) {
					frm.events.open_purchase_order_dialog(frm);
				}
			}, 500);
		}
	},

	open_purchase_order_dialog: function (frm) {
		if (!frm.doc.supplier) {
			frappe.throw({
				title: __("Mandatory"),
				message: __("Please Select a Supplier"),
			});
		}
		erpnext.utils.map_current_doc({
			method: "erpnext.buying.doctype.purchase_order.purchase_order.make_purchase_receipt",
			source_doctype: "Purchase Order",
			target: frm,
			setters: {
				supplier: frm.doc.supplier,
				schedule_date: undefined,
			},
			get_query_filters: {
				docstatus: 1,
				status: ["not in", ["Closed", "On Hold"]],
				per_received: ["<", 99.99],
				company: frm.doc.company,
			},
			allow_child_item_selection: true,
			child_fieldname: "items",
			child_columns: ["item_code", "item_name", "qty", "received_qty"],
		});
	},
});