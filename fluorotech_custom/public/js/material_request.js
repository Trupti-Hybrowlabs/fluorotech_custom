frappe.ui.form.on('Material Request', {
    refresh: set_label,
    material_request_type: set_label,
    validate: set_total
});

frappe.ui.form.on('Material Request Item', {
    item_code(frm, cdt, cdn) {
        const code = locals[cdt][cdn].item_code || '';
        let warehouse = '';

        if (code.startsWith('RM')) warehouse = 'Raw Material Store – FEPL';
        else if (code.startsWith('PM')) warehouse = 'Processing Material Store – FEPL';

        if (warehouse) frappe.model.set_value(cdt, cdn, 'warehouse', warehouse);
    },
    amount: set_total,
    items_remove: set_total
});

function set_label(frm) {
    frm.fields_dict.items.grid.update_docfield_property('warehouse', 'label', __('Target Store'));
    frm.refresh_field('items');
}

function set_total(frm) {
    const total = (frm.doc.items || []).reduce((sum, row) => sum + flt(row.amount), 0);
    frm.set_value('custom_total', total);
}