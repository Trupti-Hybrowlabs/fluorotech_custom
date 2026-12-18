frappe.ui.form.on('Delivery Note', {
    setup: function (frm) {
        frm.set_query('set_warehouse', function () {
            return { filters: { name: 'Finished Goods - FEPL' } };
        });
        frm.set_query('warehouse', 'items', function () {
            return { filters: { name: 'Finished Goods - FEPL' } };
        });
    }
});