frappe.ui.form.on('Stock Entry', {
    async refresh(frm) {
        const hide_fg = [['Warehouse', 'name', 'not like', 'Finished Goods%FEPL']];

        const is_admin = ['Administrator', 'it.support@fluorotechgroup.com'].includes(frappe.session.user);

        frappe.db.get_list('Warehouse', {
            or_filters: [
                ['name', 'like', 'Finish Stock Store%'],
                ['name', 'like', 'Bush Stock Store%']
            ],
            pluck: 'name'
        }).then(names => {
            const target_query = () => {
                if (is_admin) return {};  
                if (frm.doc.stock_entry_type === 'Material Receipt')
                    return { filters: { name: ['in', names] } };
                if (frm.doc.stock_entry_type === 'Material Transfer' && is_admin) return {};
                if (frm.doc.stock_entry_type === 'Material Transfer' && frm.is_new() && !is_admin)
                    return { filters: hide_fg };
                return { filters: { company: frm.doc.company } };
            };

            const source_query = () => {
                if (is_admin) return {};  
                if (frm.doc.stock_entry_type === 'Material Transfer' && is_admin) return {};
                if (frm.doc.stock_entry_type === 'Material Transfer' && frm.is_new()) return { filters: hide_fg };
                return { filters: { company: frm.doc.company } };
            };

            frm.set_query('to_warehouse', target_query);
            frm.set_query('t_warehouse', 'items', target_query);
            frm.set_query('from_warehouse', source_query);
            frm.set_query('s_warehouse', 'items', source_query);
        });

        const purposes = ['Material Transfer for Manufacture', 'Manufacture'];
        if (!frm.is_new() || !frm.doc.work_order || !purposes.includes(frm.doc.purpose)) return;

        const wo = await frappe.db.get_doc('Work Order', frm.doc.work_order);
        if (wo.custom_sub_work_order_type !== 'Stock Bush Process') return;

        const is_manufacture = frm.doc.purpose === 'Manufacture';
        const items = frm.doc.items || [];

        const correct = items.length === 1
            && items[0].item_code === wo.production_item
            && (!is_manufacture || items[0].is_finished_item);
        if (correct) return;

        const res = await frappe.db.get_value('Item', wo.production_item, ['item_name', 'stock_uom']);
        const item = res.message;
        const qty = flt(frm.doc.fg_completed_qty);

        frm.clear_table('items');

        const row = frm.add_child('items');
        Object.assign(row, {
            item_code: wo.production_item,
            item_name: item.item_name,
            uom: item.stock_uom,
            stock_uom: item.stock_uom,
            conversion_factor: 1,
            qty: qty,
            transfer_qty: qty,
            use_serial_batch_fields: 1,
            s_warehouse: is_manufacture ? '' : wo.source_warehouse,
            t_warehouse: is_manufacture ? wo.fg_warehouse : wo.wip_warehouse,
            is_finished_item: is_manufacture ? 1 : 0
        });

        frm.refresh_field('items');
    },

    custom_quality_inspection_template: function(frm) {
        frm.clear_table('custom_parameters');

        if (frm.doc.custom_quality_inspection_template) {
            frappe.db.get_doc('Quality Inspection Template', frm.doc.custom_quality_inspection_template)
                .then((doc) => {
                    (doc.item_quality_inspection_parameter || []).forEach((row) => {
                        frm.add_child('custom_parameters').parameter = row.specification;
                    });
                    frm.refresh_field('custom_parameters');
                });
        } else {
            frm.refresh_field('custom_parameters');
        }
    },

    stock_entry_type(frm) {
        if (frm.doc.stock_entry_type !== 'Material Receipt') return;
        frm.set_value('to_warehouse', '');
        frm.doc.items.forEach(r =>
            frappe.model.set_value(r.doctype, r.name, 't_warehouse', ''));
    }
});