// frappe.ui.form.on('Stock Entry', {
//     refresh: function(frm) {
//         handle_work_order_series(frm);
//     },
//     work_order: function(frm) {
//         handle_work_order_series(frm);
//     }
// });

// function handle_work_order_series(frm) {
//     if (!frm.doc.work_order) return;

//     frappe.db.get_value('Work Order', frm.doc.work_order, 'custom_series')
//         .then((r) => {
//             let series = r.message ? r.message.custom_series : null;
//             if (!series) return;

//             let from_warehouse, to_warehouse;
//             if (series.startsWith("CIC")) {
//                 from_warehouse = "Machining Store – FEPL";
//                 to_warehouse = "Under Quality Inspection - FEPL";
//             } else if (series.startsWith("SF")) {
//                 from_warehouse = "Molding Store – FEPL";
//                 to_warehouse = "Inward Machining Store  – FEPL";
//             }
//             if (from_warehouse && to_warehouse) {
//                 frm.set_value('from_warehouse', from_warehouse);
//                 frm.set_value('to_warehouse', to_warehouse);
//             }

//             let type = frm.doc.stock_entry_type;
//             let filters;

//             if (type === 'Material Transfer for Manufacture') {
//                 if (series === 'SF.####') {
//                     filters = { s: { custom_se_source_sf: 1 }, t: { custom_se_target_sf: 1 } };
//                 } else if (series === 'CIC.####') {
//                     filters = { s: { custom_se_source_cic: 1 }, t: { custom_se_target_cic: 1 } };
//                 }
//             } else if (type === 'Manufacture') {
//                 if (series === 'SF.####') {
//                     filters = { s: { custom_mfg_source_sf: 1 }, t: { custom_mfg_target_sf: 1 } };
//                 } else if (series === 'CIC.####') {
//                     filters = { s: { custom_mfg_source_cic: 1 }, t: { custom_mfg_target_cic: 1 } };
//                 }
//             }

//             if (filters) {
//                 frm.set_query('s_warehouse', 'items', () => ({ filters: filters.s }));
//                 frm.set_query('t_warehouse', 'items', () => ({ filters: filters.t }));
//             }
//         });
// }


frappe.ui.form.on('Stock Entry', {
    async refresh(frm) {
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
    }
});