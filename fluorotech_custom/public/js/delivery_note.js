frappe.ui.form.on('Delivery Note', {
    setup: function (frm) {
        const is_admin = ['Administrator', 'it.support@fluorotechgroup.com'].includes(frappe.session.user);
        frm.set_query('set_warehouse', function () {
            if (is_admin) return {};
            return { filters: { name: 'Finished Goods - FEPL' } };
        });
        frm.set_query('warehouse', 'items', function () {
            if (is_admin) return {};
            return { filters: { name: 'Finished Goods - FEPL' } };
        });
    }
});