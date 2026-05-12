from flask import Blueprint, render_template, request, jsonify, g, flash, redirect, url_for
from .utils import require_role, dictfetchall, dictfetchone

menu_bp = Blueprint('menu', __name__)

@menu_bp.route('/menu', methods=['GET'])
def view_menu():
    cursor = g.db.cursor()
    cursor.execute("""
        SELECT m.id, m.name, m.description, m.price, m.is_available, c.name as category_name
        FROM MenuItems m
        LEFT JOIN Categories c ON m.category_id = c.id
        ORDER BY c.name, m.name
    """)
    items = dictfetchall(cursor)
    cursor.close()
    
    return render_template('menu.html', items=items)

@menu_bp.route('/admin/menu', methods=['GET', 'POST'])
@require_role('admin')
def manage_menu():
    cursor = g.db.cursor()
    if request.method == 'POST':
        # Add new item
        name = request.form['name']
        description = request.form['description']
        price = float(request.form['price'])
        category_id = int(request.form['category_id'])
        inventory_id = request.form.get('inventory_id')
        inventory_id = int(inventory_id) if inventory_id else None
        
        try:
            cursor.execute("""
                INSERT INTO MenuItems (name, description, price, category_id, inventory_id, is_available)
                VALUES (:1, :2, :3, :4, :5, 1)
            """, (name, description, price, category_id, inventory_id))
            g.db.commit()
            flash('Menu item added successfully', 'success')
        except Exception as e:
            g.db.rollback()
            flash(f'Error adding item: {str(e)}', 'danger')
        return redirect(url_for('menu.manage_menu'))
        
    # GET request - list items
    cursor.execute("""
        SELECT m.id, m.name, m.description, m.price, m.is_available, 
               c.name as category_name, i.item_name as inventory_name
        FROM MenuItems m
        LEFT JOIN Categories c ON m.category_id = c.id
        LEFT JOIN InventoryItems i ON m.inventory_id = i.id
        ORDER BY m.id DESC
    """)
    items = dictfetchall(cursor)
    
    cursor.execute("SELECT id, name FROM Categories")
    categories = dictfetchall(cursor)
    
    cursor.execute("SELECT id, item_name FROM InventoryItems")
    inventory_items = dictfetchall(cursor)
    
    cursor.close()
    return render_template('admin/manage_menu.html', items=items, categories=categories, inventory=inventory_items)

@menu_bp.route('/admin/menu/<int:id>/edit', methods=['POST'])
@require_role('admin')
def edit_menu(id):
    name = request.form['name']
    price = float(request.form['price'])
    is_available = int(request.form.get('is_available', 1))
    
    cursor = g.db.cursor()
    try:
        cursor.execute("""
            UPDATE MenuItems 
            SET name = :1, price = :2, is_available = :3
            WHERE id = :4
        """, (name, price, is_available, id))
        g.db.commit()
        flash('Menu item updated', 'success')
    except Exception as e:
        g.db.rollback()
        flash('Error updating item', 'danger')
    finally:
        cursor.close()
    return redirect(url_for('menu.manage_menu'))

@menu_bp.route('/admin/menu/<int:id>/delete', methods=['POST'])
@require_role('admin')
def delete_menu(id):
    cursor = g.db.cursor()
    try:
        cursor.execute("DELETE FROM MenuItems WHERE id = :1", (id,))
        g.db.commit()
        flash('Menu item deleted', 'success')
    except Exception as e:
        g.db.rollback()
        flash('Error deleting item', 'danger')
    finally:
        cursor.close()
    return redirect(url_for('menu.manage_menu'))
