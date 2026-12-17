frappe.ui.form.on("Work Order", {
    refresh(frm) {
        if (frm.doc.custom_range_of_size) {
            set_range_options(frm);
        }
        if (!frm.is_new() && !frm.doc.custom_density) {
            update_item_values(frm, true);
        }
        if (frm.doc.docstatus === 0) {
            setTimeout(() => {
                fetch_fifo_batches_for_all_items(frm);
            }, 300);
        }
        if (frm.doc.custom_total_mold_weight && frm.doc.required_items && frm.doc.required_items.length) {
            frm.doc.required_items.forEach(row => {
                if (row.custom_required_qty_1 !== frm.doc.custom_total_mold_weight) {
                    frappe.model.set_value(row.doctype, row.name, 'custom_required_qty_1', frm.doc.custom_total_mold_weight);
                }
            });
            frm.refresh_field('required_items');
        }
        if (frm.doc.custom_series === 'SF.####'
            && frm.doc.custom_sub_work_order_type !== 'Stock Bush Process'
            && !frm.doc.custom_out_source_process
            && frm.doc.docstatus === 1
            && ['Submitted', 'Not Started'].includes(frm.doc.status)) {
            if (frm.doc.custom_material_transferred) {
                frm.page.set_indicator(__('Material Transfer Completed'), 'purple');
            } else {
                frm.page.set_indicator(__('Transfer Pending'), 'orange');
            }
        }
        // frm.set_query('source_warehouse', () => ({ filters: { custom_batch_making: 1 } }));
        // frm.set_query('source_warehouse', 'required_items', () => ({ filters: { custom_batch_making: 1 } }));
        // frm.set_query('fg_warehouse', () => ({ filters: { custom_molding: 1 } }));
        frm.is_new() && set_processes(frm);
        frm.is_new() && set_cic_processes(frm);
        set_warehouse_filters(frm);
        render_operation_ui(frm);  
        add_open_qi_button(frm); 
        // color_material_request_button();
    },
    onload: function(frm) { frm.is_new() && set_processes(frm); frm.is_new() && set_cic_processes(frm); },
    
    custom_range_of_size(frm) {
        set_range_options(frm);
    },
    source_warehouse(frm) {
        setTimeout(() => fetch_fifo_batches_for_all_items(frm), 1000);
    },
    
    custom_mounlding_press_mc(frm) { 
        calculate_item_pressure(frm); 
        // calculate_pressure_two(frm);
    },
    
    custom_od(frm) { 
        calculate_item_pressure(frm);
        calculate_pressure_in_kg(frm);
        calculate_weight(frm);
        // calculate_pressure_two(frm); 
    },
    
    custom_id(frm) { 
        calculate_item_pressure(frm);
        calculate_pressure_in_kg(frm);
        calculate_weight(frm);
        // calculate_pressure_two(frm); 
    },
    
    custom_material_pressure(frm) { 
        calculate_item_pressure(frm); 
    },
    
    custom_press_mc_no(frm) { 
        calculate_pressure_in_kg(frm); 
    },
    
    custom_material_pressure_two(frm) { 
        calculate_pressure_in_kg(frm); 
        // calculate_pressure_two(frm); 
    },
    
    custom_length_(frm) {
        calculate_item_pressure(frm);
        calculate_pressure_in_kg(frm);
        calculate_weight(frm);
        // calculate_pressure_two(frm); 
    },

    custom_item_pressure(frm) {
        let rounded_pressure = Math.round(flt(frm.doc.custom_item_pressure));
        frm.set_value('custom_pressure_two', rounded_pressure ? rounded_pressure / 2 : 0);
    },
    
    custom_density(frm) { 
        calculate_weight(frm); 
    },
    
    custom_bush_quantity(frm) { 
        calculate_total_mold_weight(frm);
        // if (!frm.doc.production_plan_sub_assembly_item || !frm.doc.custom_bush_quantity) return;
        
        // frappe.call({
        //     method: 'frappe.client.get_list',
        //     args: {
        //         doctype: 'Work Order',
        //         filters: {
        //             production_plan: frm.doc.production_plan,
        //             production_plan_item: ['!=', '']
        //         },
        //         fields: ['name']
        //     },
        //     callback: function(r) {
        //         if (!r.message || !r.message.length) return;
                
        //         r.message.forEach(wo => {
        //             frappe.db.get_doc('Work Order', wo.name).then(doc => {
        //                 if (doc.required_items.find(i => i.item_code === frm.doc.production_item)) {
        //                     frappe.call({
        //                         method: 'fluorotech_custom.config.py.work_order.update_work_order_qty',
        //                         args: {
        //                             work_order_name: wo.name,
        //                             qty_value: flt(frm.doc.custom_bush_quantity)
        //                         }
        //                     });
        //                 }
        //             });
        //         });
        //     }
        // });
    },
    
    custom_weight(frm) { 
        calculate_total_mold_weight(frm); 
    },
    required_items_add(frm, cdt, cdn) {
        calculate_total_mold_weight(frm);
    },
    custom_sub_work_order_type(frm) { 
        update_item_values(frm, false); 
        set_stock_bush_warehouses(frm);
        set_processes(frm);
        if (frm.doc.custom_sub_work_order_type === 'Forging process') {
            add_default_foreign_process_rows(frm);
        } else {
            frm.clear_table('custom_foreign_process');
            frm.refresh_field('custom_foreign_process');
        }
    },
    custom_moulding_completed(frm) {
        if (frm.doc.custom_moulding_completed) {
            frm.set_value('custom_moulding_completed_date', frappe.datetime.now_date());
        } else {
            frm.set_value('custom_moulding_completed_date', '');
        }
    },
    
    // custom__sintering_completed(frm) {
    //     if (frm.doc.custom__sintering_completed) {
    //         frm.set_value('custom_sintering_completed_date', frappe.datetime.now_date());
    //     } else {
    //         frm.set_value('custom_sintering_completed_date', '');
    //     }
    // },
    
    // custom_post_cooling_completed(frm) {
    //     if (frm.doc.custom_post_cooling_completed) {
    //         frm.set_value('custom_post_cooling_date', frappe.datetime.now_date());
    //     } else {
    //         frm.set_value('custom_post_cooling_date', '');
    //     }
    // },
    
    // custom_straightening_completed(frm) {
    //     if (frm.doc.custom_straightening_completed) {
    //         frm.set_value('custom_straightening_completed_date', frappe.datetime.now_date());
    //     } else {
    //         frm.set_value('custom_straightening_completed_date', '');
    //     }
    // },
    
    custom_return_to_moulding_stage(frm) {
        if (frm.doc.custom_return_to_moulding_stage) {
            frm.set_value('custom_return_to_moulding_stage_date', frappe.datetime.now_date());
        } else {
            frm.set_value('custom_return_to_moulding_stage_date', '');
        }
    },
    // custom_lathe(frm) {
    //     if (frm.doc.custom_lathe) {
    //         frm.set_value('custom_lathe_date', frappe.datetime.now_date());
    //     } else {
    //         frm.set_value('custom_lathe_date', '');
    //     }
    // },
    // custom_cnc(frm) {
    //     if (frm.doc.custom_cnc) {
    //         frm.set_value('custom_cnc_date', frappe.datetime.now_date());
    //     } else {
    //         frm.set_value('custom_cnc_date', '');
    //     }
    // },
    // custom_vmc(frm) {
    //     if (frm.doc.custom_vmc) {
    //         frm.set_value('custom_vmc_date', frappe.datetime.now_date());
    //     } else {
    //         frm.set_value('custom_vmc_date', '');
    //     }
    // },
    custom_deburing(frm) {
        if (frm.doc.custom_deburing) {
            frm.set_value('custom_deburing_date', frappe.datetime.now_date());
        } else {
            frm.set_value('custom_deburing_date', '');
        }
    },
    custom_machining_completed(frm) {
        if (frm.doc.custom_machining_completed) {
            frm.set_value('custom_machining_completed_date', frappe.datetime.now_date());
        } else {
            frm.set_value('custom_machining_completed_date', '');
        }
    },
    
    // before_save: function(frm) {
    //     fetch_fifo_batches_for_all_items(frm);
    // }

    before_submit: function(frm) {
        if (frm.doc.custom_series !== 'SF.####') return;
        if (frm.doc.custom_sub_work_order_type === 'Stock Bush Process') return;
        let checks = (frm.doc.required_items || [])
            .filter(row => row.item_code)
            .map(row => {
                let required_qty = flt(frm.doc.custom_total_mold_weight || row.required_qty);
                if (required_qty <= 0) return Promise.resolve(null);

                return Promise.resolve(
                    frappe.call({
                        method: 'erpnext.stock.doctype.batch.batch.get_batch_qty',
                        args: {
                            item_code: row.item_code,
                            warehouse: 'Raw Material Store – FEPL',
                            posting_date: frappe.datetime.get_today(),
                            posting_time: frappe.datetime.now_time()
                        }
                    })
                ).then(r => {
                    let available = (r.message || [])
                        .filter(b => flt(b.qty) > 0)
                        .reduce((sum, b) => sum + flt(b.qty), 0);

                    if (available + 0.0005 < required_qty) {
                        return {
                            item_code: row.item_code,
                            warehouse: 'Raw Material Store – FEPL',
                            required: required_qty,
                            available: flt(available, 3),
                            shortage: flt(required_qty - available, 3)
                        };
                    }
                    return null;
                });
            });

        return Promise.all(checks).then(results => {
            let errors = results.filter(Boolean);

            if (errors.length) {
                frappe.validated = false;
                frappe.msgprint({
                    title: __('Work Order cannot be submitted'),
                    indicator: 'red',
                    wide: true,
                    message: `
                        <p>${__('Raw Material Store does not have enough batch quantity for the following items:')}</p>
                        <table class="table table-bordered">
                            <thead>
                                <tr>
                                    <th>${__('Item')}</th>
                                    <th>${__('Warehouse')}</th>
                                    <th class="text-right">${__('Required Qty')}</th>
                                    <th class="text-right">${__('Available Qty')}</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${errors.map(e => `
                                    <tr>
                                        <td><b>${e.item_code}</b></td>
                                        <td>${e.warehouse}</td>
                                        <td class="text-right">${e.required}</td>
                                        <td class="text-right">${e.available}</td>
                                    </tr>`).join('')}
                            </tbody>
                        </table>
                        <p>${__('Please add the stock in Raw Material Store – FEPL and then submit.')}</p>
                    `
                });
            }
        });
    },

    custom_series: function(frm) {
        frm.clear_table('custom_process_tracking');
        set_processes(frm);
        set_warehouse_filters(frm);
        frm.clear_table('custom_process');
        set_cic_processes(frm);   
    },
    // custom_enable_process_tracking: function(frm) {
    //     (frm.doc.custom_process_tracking || []).forEach(row =>
    //         frappe.model.set_value(row.doctype, row.name, 'completed', frm.doc.custom_enable_process_tracking ? 1 : 0)
    //     );
    //     frm.refresh_field('custom_process_tracking');
    // },
    custom_enable_process: function(frm) {
        if (frm.doc.custom_enable_process) {
            set_cic_processes(frm);
        } else {
            frm.clear_table('custom_process');
            frm.refresh_field('custom_process');
        }
    },
});


frappe.ui.form.on('Work Order Item', {
    item_code(frm, cdt, cdn) {
        update_item_values(frm, false);
        
    },
    source_warehouse(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        frappe.model.set_value(cdt, cdn, 'custom_batch_display', '');
        frappe.model.set_value(cdt, cdn, 'custom_batch_no', '');
        if (!row.item_code || !row.source_warehouse) return;

        frappe.model.set_value(cdt, cdn, 'custom_batch_no', '');

        setTimeout(() => {
            fetch_fifo_batches_for_single_row(frm, row, cdt, cdn);
        }, 300);
    },
    custom_material_request(frm, cdt, cdn) {
        window.open('/material-request', '_blank');
    }
});
function set_range_options(frm) {
    let range = frm.doc.custom_range_of_size;
    
    if (!range) {
        frm.set_df_property('custom_od', 'options', []);
        frm.set_df_property('custom_id', 'options', []);
        return;
    }
    
    ['od', 'id'].forEach(field => {
        frappe.call({
            method: `fluorotech_custom.config.py.work_order.get_${field}_values`,
            args: {range_of_size: range},
            callback: function(r) {
                if (r.message) {
                    frm.set_df_property(`custom_${field}`, 'options', [''].concat(r.message));
                    frm.refresh_field(`custom_${field}`);
                }
            }
        });
    });
}


function update_item_values(frm, is_refresh = false) {
    if (!frm.doc.required_items || !frm.doc.required_items.length) return;
    
    let first_item_code = frm.doc.required_items[0].item_code;
    if (!first_item_code) return;
    
    frappe.db.get_value(
        'Item',
        first_item_code,
        ['custom_combine_density', 'custom_material_pressure_one', 'custom_material_pressure_two'],
        function(r) {
            if (!r) return;
            
            let is_hot_compression = frm.doc.custom_sub_work_order_type === 'Hot Compression Process';
            
            if (is_refresh) {
                frm.doc.custom_density = r.custom_combine_density || 0;
                frm.doc.custom_material_pressure = is_hot_compression ? 0 : (r.custom_material_pressure_one || 0);
                frm.doc.custom_material_pressure_two = is_hot_compression ? (r.custom_material_pressure_two || 0) : 0;
                
                frm.refresh_field('custom_density');
                frm.refresh_field('custom_material_pressure');
                frm.refresh_field('custom_material_pressure_two');
            } else {
                frm.set_value('custom_density', r.custom_combine_density || 0);
                
                if (is_hot_compression) {
                    frm.set_value('custom_material_pressure_two', r.custom_material_pressure_two || 0);
                } else {
                    frm.set_value('custom_material_pressure', r.custom_material_pressure_one || 0);
                }
            }
        }
    );
}

function calculate_pressure(frm, field_name, material_field, machine_field) {
    let {custom_od: od, custom_id: id, custom_length_: length} = frm.doc;
    let material_pressure = frm.doc[material_field];
    let machine = frm.doc[machine_field];
    
    if (!od || !id || !material_pressure || !machine) return;
    
    frappe.call({
        method: 'fluorotech_custom.config.py.work_order.pressure',
        args: {
            od: od,
            id: id,
            length: length || 0,
            material_pressure: material_pressure,
            moulding_press_mc: machine
        },
        callback: function(r) {
            if (r.message !== undefined && r.message !== null) {
                frm.set_value(field_name, r.message);
            }
        }
    });
}

function calculate_item_pressure(frm) {
    calculate_pressure(frm, 'custom_item_pressure', 'custom_material_pressure', 'custom_mounlding_press_mc');
}

// function calculate_pressure_two(frm) {
//     calculate_pressure(frm, 'custom_pressure_two', 'custom_material_pressure_two', 'custom_mounlding_press_mc');
// }

function calculate_pressure_in_kg(frm) {
    calculate_pressure(frm, 'custom_pressure_in_kg', 'custom_material_pressure_two', 'custom_press_mc_no');
}

// function calculate_weight(frm) {
//     let {custom_od: od, custom_id: id, custom_length_: length, custom_density: density} = frm.doc;
    
//     if (!od || !id || !length || !density) return;
    
//     frappe.call({
//         method: 'fluorotech_custom.config.py.work_order.weight',
//         args: {od, id, length, density},
//         callback: function(r) {
//             if (r.message) {
//                 frm.set_value('custom_weight', r.message / 10);
//             }
//         }
//     });
// }

function calculate_weight(frm) {
    let {custom_od: od, custom_id: id, custom_length_: length, custom_density: density} = frm.doc;
    
    if (!od || !id || !length || !density) return;
    
    frappe.call({
        method: 'fluorotech_custom.config.py.work_order.weight',
        args: {od, id, length, density},
        callback: function(r) {
            if (r.message) {
                let weight = parseFloat((r.message / 10).toFixed(3));
                frm.set_value('custom_weight', weight);
            }
        }
    });
}

function calculate_total_mold_weight(frm) {
    let bush_qty = parseFloat(frm.doc.custom_bush_quantity) || 0;
    let weight = parseFloat(frm.doc.custom_weight) || 0;
    
    if (!bush_qty || !weight) return;
    
    let mold = (bush_qty * weight).toFixed(3);
    
    frm.set_value('custom_total_mold_weight', mold);
    
    if (!frm.doc.required_items || !frm.doc.required_items.length) return;
    
    frm.doc.required_items.forEach(row => {
        frappe.model.set_value(row.doctype, row.name, 'custom_batch_no', '');
    });
    frm.refresh_field('required_items');
    
    setTimeout(() => {
        fetch_fifo_batches_for_all_items(frm);
    }, 300);
}
function fetch_fifo_batches_for_all_items(frm) {
    if (!frm.doc.required_items || frm.doc.required_items.length === 0) {
        return;
    }
    
    frm.doc.required_items.forEach((row, idx) => {
        if (row.item_code && (frm.doc.custom_total_mold_weight || row.required_qty)) {
            fetch_fifo_batches_for_single_row(frm, row, row.doctype, row.name);
        }
    });
}
function fetch_fifo_batches_for_single_row(frm, row, cdt = null, cdn = null) {
    let required_qty = frm.doc.custom_total_mold_weight || row.required_qty || 0;
    if (required_qty <= 0) return;

    if (!row.source_warehouse) {
        frappe.show_alert({ message: `Source warehouse missing for ${row.item_code}`, indicator: 'orange' });
        return;
    }

    frappe.call({
        method: 'erpnext.stock.doctype.batch.batch.get_batch_qty',
        args: {
            item_code: row.item_code,
            warehouse: 'Raw Material Store – FEPL',
            posting_date: frappe.datetime.get_today(),
            posting_time: frappe.datetime.now_time()
        },
        callback: async function(r) {
            // const RM_WAREHOUSE = 'Raw Material Store – FEPL';
            // const total = list => (list || []).reduce((sum, b) => sum + Math.max(flt(b.qty), 0), 0);
            // let source_qty = total(r.message);

            // if (source_qty + 0.0005 < flt(required_qty) && row.source_warehouse !== RM_WAREHOUSE) {
            //     let rm = await frappe.call({
            //         method: 'erpnext.stock.doctype.batch.batch.get_batch_qty',
            //         args: {
            //             item_code: row.item_code,
            //             warehouse: RM_WAREHOUSE,
            //             posting_date: frappe.datetime.get_today(),
            //             posting_time: frappe.datetime.now_time()
            //         }
            //     });
            //     let rm_qty = total(rm.message);

            //     if (rm_qty > 0 && (source_qty <= 0 || rm_qty + 0.0005 >= flt(required_qty))) {
            //         r.message = rm.message;
            //     }
            // }
            if (!r.message || r.message.length === 0) {
                row._batch_shortage = required_qty;
                row._batch_available = 0;
                if (row.custom_batch_no || row.custom_batch_display) {
                    frappe.model.set_value(cdt, cdn, "custom_batch_no", "");
                    frappe.model.set_value(cdt, cdn, "custom_batch_display", "");
                }
                return;
            }

            let batches = r.message
                .filter(b => b.qty > 0)
                .sort((a, b) => a.batch_no > b.batch_no ? 1 : -1);

            let remaining_qty = required_qty;
            let batch_data = [];

            for (let batch of batches) {
                if (remaining_qty <= 0) break;

                let qty_to_take = Math.min(batch.qty, remaining_qty);
                batch_data.push({
                    batch: batch.batch_no,
                    qty: parseFloat(qty_to_take.toFixed(3))
                });
                remaining_qty -= qty_to_take;
            }

            row._batch_shortage = remaining_qty > 0 ? parseFloat(remaining_qty.toFixed(3)) : 0;
            row._batch_available = parseFloat((required_qty - remaining_qty).toFixed(3));

            if (batch_data.length === 0) {
                if (row.custom_batch_no || row.custom_batch_display) {
                    frappe.model.set_value(cdt, cdn, "custom_batch_no", "");
                    frappe.model.set_value(cdt, cdn, "custom_batch_display", "");
                }
                return;
            }

            let batch_string = batch_data.map(b => `${b.batch}:${b.qty}`).join(',');
            let display_string = batch_data.map(b => b.batch).join(', ');

            if (cdt && cdn) {
                frappe.model.set_value(cdt, cdn, "custom_batch_no", batch_string);
                frappe.model.set_value(cdt, cdn, "custom_batch_display", display_string); 
            } else {
                row.custom_batch_no = batch_string;
            }

            frm.refresh_field("required_items");
        }
    });
}

function set_processes(frm) {
    if (frm.doc.custom_series !== 'SF.####') return;

    const is_strip = frm.doc.custom_sub_work_order_type === 'Strip Section Process';

    if (!is_strip) {
        (frm.doc.custom_process_tracking || [])
            .filter(r => ['Skiving', 'Etching'].includes(r.process_ct))
            .forEach(r => frm.get_field('custom_process_tracking').grid.grid_rows_by_docname[r.name]?.remove());
    }

    const processes = [
        'Molding',
        'Sintering',
        'Straightening',
        'Post Curing',
        ...(is_strip ? ['Skiving', 'Etching'] : [])
    ];

    const existing = (frm.doc.custom_process_tracking || []).map(r => r.process_ct);
    processes
        .filter(p => !existing.includes(p))
        .forEach(p => {
            let row = frm.add_child('custom_process_tracking');
            row.process_ct = p;
            // row.completed = frm.doc.custom_enable_process_tracking ? 1 : 0;
        });

    frm.refresh_field('custom_process_tracking');
}


function set_warehouse_filters(frm) {
    let series = frm.doc.custom_series;
    
    if (series === 'SF.####') {
        frm.set_query('source_warehouse', () => ({ filters: { custom_source_sf: 1 } }));
        frm.set_query('source_warehouse', 'required_items', () => ({ filters: { custom_source_sf: 1 } }));
        frm.set_query('fg_warehouse', () => ({ filters: { custom_target_sf: 1 } }));
    } else if (series === 'CIC.####') {
        frm.set_query('source_warehouse', () => ({ filters: { custom_source_cic: 1 } }));
        frm.set_query('source_warehouse', 'required_items', () => ({ filters: { custom_source_cic: 1 } }));
        frm.set_query('fg_warehouse', () => ({ filters: { custom_target_cic: 1 } }));
    } else {
        frm.set_query('source_warehouse', () => ({ filters: {} }));
        frm.set_query('source_warehouse', 'required_items', () => ({ filters: {} }));
        frm.set_query('fg_warehouse', () => ({ filters: {} }));
    }
}

function add_default_foreign_process_rows(frm) {
    if (frm.doc.custom_foreign_process && frm.doc.custom_foreign_process.length > 0) {
        frm.clear_table('custom_foreign_process');
    }

    const default_operations = [
        "Forging/RM Receipt",
        "Semi finish machining 1st side",
        "Semi finish machining 2nd side",
        "CNC Machining 1st side",
        "CNC Machining 2nd side",
        "VMC Operation 1 - Sealent hole operation (Verticle Sealent hole) (If Applicable)",
        "VMC Operation 2 - Sealent hole operation (Horizontal Sealent hole) (If Applicable)",
        "CNC Machining 3rd side ID Finish",
        "NDT Testing (If Applicable)",
        "ENP Coating (OUTSOURCE) & Inward Insp at FTE (If Applicable)",
        "Insert Pressing 1",
        "Relaxation",
        "Insert Pressing 2",
        "Radius machining/Ball height",
        "Final Inspection",
        "Pre-Dispatch Inspection",
        "Packing & Dispatch",
    ];

    default_operations.forEach(function(op) {
        let row = frm.add_child('custom_foreign_process');
        row.operation_sequence = op;
    });

    frm.refresh_field('custom_foreign_process');
}
function set_cic_processes(frm) {
    if (frm.doc.custom_series !== 'CIC.####') return;
    if (!frm.doc.custom_enable_process) return;  

    const processes = ['Lathe', 'CNC', 'VMC',  'Deburing'];

    const existing = (frm.doc.custom_process || []).map(r => r.cic_process_ct);
    processes
        .filter(p => !existing.includes(p))
        .forEach(p => {
            let row = frm.add_child('custom_process');
            row.cic_process_ct = p;
        });

    frm.refresh_field('custom_process');
}

frappe.ui.form.on('Process CT', {
    qty_produced(frm, cdt, cdn) {
        calculate_process_ct_qty_accepted(frm, cdt, cdn);
    },
    rejection_qty(frm, cdt, cdn) {
        calculate_process_ct_qty_accepted(frm, cdt, cdn);
    },
    rejected(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (!row.rejected) {
            frappe.model.set_value(cdt, cdn, 'rejection_qty', 0);
        }
        calculate_process_ct_qty_accepted(frm, cdt, cdn);
    }
});
function calculate_process_ct_qty_accepted(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    let qty_produced = flt(row.qty_produced);
    let rejection_qty = flt(row.rejection_qty);
    let qty_accepted = qty_produced - rejection_qty;
    frappe.model.set_value(cdt, cdn, 'qty_accepted', qty_accepted);
    frm.refresh_field('custom_process_tracking');
}

frappe.ui.form.on('CIC Process CT', {
    qty_produced(frm, cdt, cdn) {
        calculate_qty_accepted(frm, cdt, cdn);
    },
    qty_rejected(frm, cdt, cdn) {
        calculate_qty_accepted(frm, cdt, cdn);
    }
});
function calculate_qty_accepted(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    let qty_produced = flt(row.qty_produced);
    let qty_rejected = flt(row.qty_rejected);
    let qty_accepted = qty_produced - qty_rejected;
    frappe.model.set_value(cdt, cdn, 'qty_accepted', qty_accepted);
    frm.refresh_field('custom_process');
}

frappe.ui.form.on('Work Order', {
    onload: function(frm) {
        if (!frm.is_new() && !frm._wo_qr_loaded) {
            load_work_order_qr_code(frm);
        } else if (!frm.is_new() && frm._wo_qr_loaded) {
            restore_work_order_qr_from_cache(frm);
        } else {
            show_wo_qr_empty_state(frm);
        }
    },
    refresh: function(frm) {
        if (!frm.is_new() && !frm._wo_qr_loaded) {
            load_work_order_qr_code(frm);
        } else if (!frm.is_new() && frm._wo_qr_loaded) {
            restore_work_order_qr_from_cache(frm);
        } else {
            show_wo_qr_empty_state(frm);
        }
    },
    after_save: function(frm) {
        frm._wo_qr_loaded = false;
        frm._cached_wo_qr_data = null;
        load_work_order_qr_code(frm);
    }
});
function load_work_order_qr_code(frm) {
    frappe.call({
        method: 'fluorotech_custom.config.py.work_order.generate_work_order_qr_code',
        args: {
            work_order_name: frm.doc.name
        },
        callback: function(response) {
            if (response.message && response.message.work_order_qr) {
                let qr_data = response.message.work_order_qr;
                frm._cached_wo_qr_data = qr_data;
                frm._wo_qr_loaded = true;
                render_wo_qr_html(frm, qr_data);
            } else {
                frm._wo_qr_loaded = false;
                frm._cached_wo_qr_data = null;
                show_wo_qr_empty_state(frm);
            }
        },
        error: function(err) {
            frm._wo_qr_loaded = false;
            frm._cached_wo_qr_data = null;
            console.error('Error fetching Work Order QR code:', err);
            frm.fields_dict.custom_production_qr_code.$wrapper.html(
                `<p class="text-muted">Failed to load QR code. Please refresh.</p>`
            );
        }
    });
}
function restore_work_order_qr_from_cache(frm) {
    if (frm._cached_wo_qr_data) {
        render_wo_qr_html(frm, frm._cached_wo_qr_data);
    }
}
function render_wo_qr_html(frm, qr_data) {
    let html = `
        <div style="text-align:center; padding: 15px; background:#f8f9fa; border-radius:8px; margin-top:10px;">
            <img src="${qr_data}"
                 style="width:220px; height:220px; border:1px solid #ddd; border-radius:6px; padding:8px; background:white;" />
            <br>
            <button class="btn btn-primary btn-sm" id="download_wo_qr" style="margin-top:10px;">
                <i class="fa fa-download"></i> Download QR Code
            </button>
        </div>
    `;
    frm.fields_dict.custom_production_qr_code.$wrapper.html(html);
    setTimeout(() => {
        $('#download_wo_qr').off('click').on('click', function() {
            const link = document.createElement('a');
            link.href = qr_data;
            link.download = `${frm.doc.name}_QR.png`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }, 100);
}
function show_wo_qr_empty_state(frm) {
    frm.fields_dict.custom_production_qr_code.$wrapper.html(
        `<p class="text-muted">QR Code will be generated after the Work Order is saved.</p>`
    );
}


// HTML OPERATIONS 

let noOfOperationsCache = null;

function render_operation_ui(frm) {
    const wrapper = frm.fields_dict.custom_operation_type.$wrapper;
    wrapper.html('<div style="font-family:monospace;font-size:12px;color:#888;padding:8px 0;">Loading operation types...</div>');

    frappe.db.get_list('No of Operations', {
        fields: ['name', 'type', 'description'],
        limit_page_length: 0,
        limit: 100000
    }).then((records) => {
        noOfOperationsCache = {};
        (records || []).forEach(rec => {
            noOfOperationsCache[rec.type] = {
                description: rec.description || ''
            };
        });
        build_ui(frm);
    });
}

function build_ui(frm) {
    const wrapper = frm.fields_dict.custom_operation_type.$wrapper;

    let typeKeys = noOfOperationsCache ? Object.keys(noOfOperationsCache) : [];

    let typeList = typeKeys.map(t => {
        const rec = noOfOperationsCache[t];
        const label = rec.description ? `${t} - ${rec.description}` : t;
        return { label: label, value: t };
    });

    let html = `
        <div class="wo-type-row" style="margin-bottom:14px;">
            <input type="text" class="wo-type-select form-control" placeholder="-- Select Type --" style="width:280px;font-family:monospace;font-size:12px;" autocomplete="off">
        </div>

        <div class="wo-table-holder"></div>
    `;

    wrapper.html(html);

    const inputEl = wrapper.find('.wo-type-select')[0];

    const awesomplete = new Awesomplete(inputEl, {
        list: typeList.map(item => item.label),
        minChars: 0,
        autoFirst: true,
        maxItems: typeList.length || 100,
        sort: false
    });

    wrapper.data('typeList', typeList);

    inputEl.addEventListener('awesomplete-selectcomplete', function(e){
        const selectedLabel = e.text.value;
        const match = typeList.find(item => item.label === selectedLabel);
        if (match) select_type(frm, match.value);
    });

    inputEl.addEventListener('focus', function(){
        awesomplete.evaluate();
    });

    if (frm.doc.custom_type) {
        highlight_active_type(frm);
        render_table(frm);
    }
}

function select_type(frm, typeKey) {
    frappe.db.get_doc('No of Operations', typeKey).then((doc) => {
        const opRows = (doc.operations || []).slice().sort((a, b) => {
            return (a.operation_no || 0) - (b.operation_no || 0);
        });

        if (!opRows.length) {
            frappe.msgprint(`No operations defined in the "Operations" table for Type "${typeKey}".`);
            return;
        }

        frm.set_value('custom_type', typeKey).then(() => {
            frm.set_value('custom_family_description', doc.description);

            frm.clear_table('custom_operation_description_detail');
            opRows.forEach(op => {
                let row = frm.add_child('custom_operation_description_detail');
                row.op_no = `Op no - ${op.operation_no}`;
                row.description = op.description || '';
                row.value = '';
            });
            frm.refresh_field('custom_operation_description_detail');

            highlight_active_type(frm);
            render_table(frm);
        });
    });
}

function highlight_active_type(frm) {
    const wrapper = frm.fields_dict.custom_operation_type.$wrapper;
    const typeList = wrapper.data('typeList') || [];
    const match = typeList.find(item => item.value === frm.doc.custom_type);
    wrapper.find('.wo-type-select').val(match ? match.label : frm.doc.custom_type);
}

function render_table(frm) {
    const wrapper = frm.fields_dict.custom_operation_type.$wrapper;
    const rows = frm.doc.custom_operation_description_detail || [];

    if (!rows.length) {
        wrapper.find('.wo-table-holder').html('<div style="padding:20px;text-align:center;color:#888;font-family:monospace;font-size:12px;">No operations available.</div>');
        return;
    }

    let headCells = rows.map(r => `
        <th style="background:#e4e8e0;padding:8px 12px;border:1px solid #ccc;font-family:monospace;font-size:12px;text-align:left;white-space:nowrap;">
            ${r.op_no || ''}
        </th>
    `).join('');

    let descCells = rows.map(r => `
        <td style="padding:10px 12px;border:1px solid #ccc;font-size:13px;white-space:pre-line;vertical-align:top;">
            ${r.description || ''}
        </td>
    `).join('');

    let tableHtml = `
        <table style="width:100%;border-collapse:collapse;">
            <thead><tr>${headCells}</tr></thead>
            <tbody>
                <tr>${descCells}</tr>
            </tbody>
        </table>
    `;

    wrapper.find('.wo-table-holder').html(tableHtml);
}


function add_open_qi_button(frm) {
    if (frm.doc.custom_series !== 'CIC.####' || !frm.doc.production_plan) return;

    frm.add_custom_button(__('Open Quality Inspection'), () => {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Work Order',
                filters: { production_plan: frm.doc.production_plan, custom_series: 'SF.####', docstatus: 1 },
                fields: ['name'],
                limit_page_length: 1
            }
        }).then(r => {
            if (!r.message.length) return frappe.msgprint(__('SF Work Order not found.'));
            let sf_wo = r.message[0].name;

            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Stock Entry',
                    filters: { work_order: sf_wo, stock_entry_type: 'Manufacture', docstatus: 1 },
                    fields: ['name', 'posting_date', 'custom_quality_inspection_template'],
                    order_by: 'creation desc',
                    limit_page_length: 0
                }
            }).then(r2 => {
                if (!r2.message.length) return frappe.msgprint(__('No Manufacture Stock Entry found.'));
                show_qi_list(r2.message);
            });
        });
    });
}

function show_qi_list(se_list) {
    let rows = se_list.map(se => `
        <tr>
            <td><a href="#" class="qi-link" data-se="${se.name}">${se.name}</a></td>
            <td>${se.custom_quality_inspection_template || ''}</td>
            <td>${se.posting_date || ''}</td>
        </tr>`).join('');

    let dialog = new frappe.ui.Dialog({
        title: __('Quality Inspections'),
        size: 'large',
        fields: [{
            fieldname: 'html',
            fieldtype: 'HTML',
            options: `
                <table class="table table-bordered">
                    <thead>
                        <tr><th>${__('Stock Entry')}</th><th>${__('Quality Stage Inspection')}</th><th>${__('Date')}</th></tr>
                    </thead>
                    <tbody>${rows}</tbody>
                </table>`
        }],
        primary_action_label: __('Rework'),
        primary_action: () => {
            rework_cancel(se_list, dialog);
        }
    });
    dialog.show();
    dialog.$wrapper.find('.qi-link').on('click', function(e) {
        e.preventDefault();
        show_qi_details($(this).data('se'));
    });
}

function show_qi_details(se_name) {
    frappe.call({
        method: 'frappe.client.get',
        args: { doctype: 'Stock Entry', name: se_name }
    }).then(res => {
        let se = res.message;
        let params = se.custom_parameters || [];
        let rows = params.length
            ? params.map(p => `<tr><td>${p.parameter || ''}</td><td>${p.value || ''}</td></tr>`).join('')
            : `<tr><td colspan="2" class="text-muted text-center">${__('No parameters found')}</td></tr>`;

        new frappe.ui.Dialog({
            title: __('Quality Inspection Details') + ' - ' + se.name,
            size: 'large',
            fields: [{
                fieldname: 'html',
                fieldtype: 'HTML',
                options: `
                    <div style="margin-bottom: 15px;">
                        <label class="text-muted">${__('Quality Stage Inspection')}</label>
                        <div>${se.custom_quality_inspection_template || ''}</div>
                    </div>
                    <label class="text-muted">${__('Parameters')}</label>
                    <table class="table table-bordered">
                        <thead><tr><th>${__('Parameter')}</th><th>${__('Value')}</th></tr></thead>
                        <tbody>${rows}</tbody>
                    </table>`
            }]
        }).show();
    });
}

function rework_cancel(se_list, dialog) {
    let d = new frappe.ui.Dialog({
        title: __('Rework'),
        fields: [{
            fieldname: 'rework_qty',
            fieldtype: 'Float',
            label: __('Rework Qty'),
            reqd: 1,
            default: cur_frm.doc.custom_rework_qty || 0
        }],
        primary_action_label: __('Submit'),
        primary_action: function(values) {
            if (flt(values.rework_qty) <= 0) {
                frappe.msgprint(__('Rework Qty must be greater than 0'));
                return;
            }
            frappe.confirm(
                __('The Manufacture Stock Entry will be cancelled and recreated with {0} qty less. Continue?', [values.rework_qty]),
                () => {
                    frappe.call({
                        method: 'fluorotech_custom.config.py.work_order.rework_manufacture_entry',
                        args: {
                            work_order: cur_frm.doc.name,
                            rework_qty: values.rework_qty,
                            stock_entry: se_list[0].name
                        },
                        freeze: true,
                        callback: function(r) {
                            if (r.message) {
                                d.hide();
                                dialog.hide();
                                frappe.show_alert({
                                    message: __('New Stock Entry {0} created and submitted', [r.message]),
                                    indicator: 'green'
                                });
                                cur_frm.reload_doc();
                            }
                        }
                    });
                }
            );
        }
    });
    d.show();
}

function set_stock_bush_warehouses(frm) {
    if (frm.doc.docstatus !== 0 || frm.doc.custom_sub_work_order_type !== 'Stock Bush Process') return;

    frm.set_value({
        source_warehouse: 'Bush Stock Store – FEPL',
        wip_warehouse: 'Inward Machining Store  – FEPL',
        fg_warehouse: 'Inward Machining Store  – FEPL'
    });
}

// frappe.ui.form.on("Work Order", {
//     refresh(frm) {
//         const $w = $(frm.page.wrapper);

//         // START dialog (Material Transfer for Manufacture)
//         $w.off("click.startqty").on("click.startqty", ".btn", function () {
//             if ($(this).text().trim() === __("Start")) {
//                 set_start_dialog_qty(frm);      // CIC
//                 set_sf_start_dialog_qty(frm);   // SF
//             }
//         });

//         // FINISH dialog (Manufacture)
//         $w.off("click.deburing").on("click.deburing", ".btn", function () {
//             if ($(this).text().trim() === __("Finish")) {
//                 set_finish_dialog_qty(frm);     // CIC
//                 set_sf_finish_dialog_qty(frm);  // SF
//             }
//         });
//     }
// });

// function wait_for_dialog_qty(callback) {
//     let tries = 0;
//     let timer = setInterval(() => {
//         tries++;
//         let d = cur_dialog;
//         let f = d && d.get_field && d.get_field("qty");
//         if (f) {
//             clearInterval(timer);
//             callback(d, f);
//         } else if (tries > 15) {
//             clearInterval(timer);
//         }
//     }, 200);
// }

// // ================= CIC =================

// // ---------- START: sub assembly produced qty ----------
// async function set_start_dialog_qty(frm) {
//     if (frm.doc.custom_series !== "CIC.####" || !frm.doc.production_plan) return;

//     let sub_qty = 0;
//     for (const r of (frm.doc.required_items || [])) {
//         const res = await frappe.call({
//             method: "frappe.client.get_list",
//             args: {
//                 doctype: "Work Order",
//                 filters: {
//                     production_plan: frm.doc.production_plan,
//                     production_item: r.item_code,
//                     docstatus: 1,
//                     production_plan_sub_assembly_item: ["is", "set"]
//                 },
//                 fields: ["produced_qty"],
//                 limit_page_length: 100
//             }
//         });
//         let produced = 0;
//         (res.message || []).forEach(w => produced += flt(w.produced_qty));
//         if (produced) {
//             sub_qty = produced;
//             break;
//         }
//     }

//     wait_for_dialog_qty((d, f) => {
//         if (sub_qty > 0) {
//             d.set_value("qty", sub_qty);
//             f.set_description(__("Max: {0}", [sub_qty]));
//         } else {
//             f.set_description("");
//         }
//     });
// }

// // ---------- FINISH: Deburing qty ----------
// function set_finish_dialog_qty(frm) {
//     if (frm.doc.custom_series !== "CIC.####") return;

//     let row = (frm.doc.custom_process || []).find(
//         r => r.cic_process_ct === "Deburing"
//     );
//     let deburing_qty = row ? flt(row.qty_produced) : 0;

//     wait_for_dialog_qty((d, f) => {
//         if (deburing_qty > 0) {
//             d.set_value("qty", deburing_qty);
//             f.set_description(__("Max: {0}", [deburing_qty]));
//         } else {
//             f.set_description("");
//         }
//     });
// }

// // ================= SF =================

// // ---------- SF START: custom_total_mold_weight ----------
// async function set_sf_start_dialog_qty(frm) {
//     if (frm.doc.custom_series !== "SF.####") return;

//     const r = await frappe.db.get_value("Work Order", frm.doc.name, "custom_total_mold_weight");
//     const mold = flt(r.message && r.message.custom_total_mold_weight);

//     wait_for_dialog_qty((d, f) => {
//         if (mold > 0) {
//             d.set_value("qty", mold);
//             f.set_description(__("Max: {0}", [mold]));
//         } else {
//             f.set_description("");
//         }
//     });
// }

// // ---------- SF FINISH: Work Order qty ----------
// function set_sf_finish_dialog_qty(frm) {
//     if (frm.doc.custom_series !== "SF.####") return;

//     const wo_qty = flt(frm.doc.qty);

//     wait_for_dialog_qty((d, f) => {
//         if (wo_qty > 0) {
//             d.set_value("qty", wo_qty);
//             f.set_description(__("Max: {0}", [wo_qty]));
//         } else {
//             f.set_description("");
//         }
//     });
// }


// function color_material_request_button() {
//     if (document.getElementById('mr-btn-style')) return;
//     const cell = '.grid-body .grid-static-col[data-fieldname="custom_material_request"]';

//     $('head').append(`<style id="mr-btn-style">
//         ${cell} .static-area::after, ${cell} button {
//             content: "MR";
//             background: #1f4e5f !important;
//             color: #fff !important;
//             border-radius: 6px;
//             padding: 3px 12px;
//             font-size: 12px;
//             cursor: pointer;
//         }
//     </style>`);

//     document.addEventListener('click', e => {
//         if (!e.target.closest(cell)) return;
//         e.stopPropagation();
//         window.open('/material-request', '_blank');
//     }, true);
// }