frappe.ui.form.on('Item', {
    onload: function(frm) {
        if (frm.is_new()) {
            frm.set_value('inspection_required_before_purchase', 1);
        }
        // load_raw_material_options(frm);
    },

    // refresh: function(frm) {
    //     load_raw_material_options(frm);
    // },

    has_batch_no: function(frm) {
        if (frm.doc.has_batch_no) {
            frm.set_value('create_new_batch', 1);
        } else {
            frm.set_value('create_new_batch', 0);
        }
    },
    setup: function(frm) {
        frm.set_query('custom_moulding_machine_no', function() {
            return {
                filters: {
                    name: ['in', [
                        'Press No-1',
                        'Press No-3',
                        'Press No-8',
                        'Press No-9',
                        'Press No-10',
                        'Press No-11',
                        'Press No-12',
                        'Press No-13',
                        'Press No-16'
                    ]]
                }
            };
        });
    }
});

frappe.ui.form.on('Item Customer Detail', {
    customer_name: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];

        if (row.customer_name && frm.doc.custom_drawing_no) {
            frappe.model.set_value(cdt, cdn, 'ref_code', frm.doc.custom_drawing_no);
        }
    }
});

// function load_raw_material_options(frm) {
//     frappe.call({
//         method: 'frappe.client.get_list',
//         args: {
//             doctype: 'Item',
//             filters: [['item_group', '=', 'Raw Material']],
//             fields: ['item_name'],
//             order_by: 'item_name asc',
//             limit_page_length: 0
//         },
//         callback: function(r) {
//             if (r.message) {
//                 let options = [''];
//                 r.message.forEach(function(item) {
//                     options.push(item.item_name);
//                 });
//                 options.sort((a, b) => a.localeCompare(b));
//                 frm.set_df_property(
//                     'custom_combine_material_name',
//                     'options',
//                     options.join('\n')
//                 );
//             }
//         }
//     });
// }