from flask import Blueprint, render_template, request, redirect, url_for, flash, g
from .utils import require_role, dictfetchall
import oracledb

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/admin/inventory', methods=['GET'])
@require_role('admin')
def manage_inventory():
    cursor = g.db.cursor()
    
    # Using low_stock_view to easily identify items
    cursor.execute("SELECT id FROM low_stock_view")
    low_stock_ids = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id, item_name, quantity, threshold, unit FROM InventoryItems ORDER BY id")
    items = dictfetchall(cursor)
    cursor.close()
    
    for item in items:
        item['is_low_stock'] = item['id'] in low_stock_ids
        
    return render_template('admin/manage_inventory.html', items=items)

@inventory_bp.route('/admin/inventory/restock', methods=['POST'])
@require_role('admin')
def restock():
    inv_id = int(request.form['inv_id'])
    qty = int(request.form['quantity'])
    
    if qty <= 0:
        flash('Quantity must be greater than 0', 'danger')
        return redirect(url_for('inventory.manage_inventory'))
        
    cursor = g.db.cursor()
    try:
        cursor.callproc('restock_item', [inv_id, qty])
        flash('Inventory restocked successfully', 'success')
    except oracledb.Error as e:
        error_obj, = e.args
        flash(f'Error restocking: {error_obj.message}', 'danger')
    finally:
        cursor.close()
        
    return redirect(url_for('inventory.manage_inventory'))
