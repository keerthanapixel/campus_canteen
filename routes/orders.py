from flask import Blueprint, render_template, request, jsonify, g, session, flash, redirect, url_for
from .utils import dictfetchall, dictfetchone
import oracledb

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/order', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    data = request.json
    cart = data.get('cart', [])
    payment_method = data.get('payment_method', 'Cash')
    
    if not cart:
        return jsonify({'error': 'Cart is empty'}), 400
        
    # Calculate total and prepare string for procedure
    cursor = g.db.cursor()
    total_amount = 0
    items_str = ""
    
    for item in cart:
        # verify price
        cursor.execute("SELECT price FROM MenuItems WHERE id = :1 AND is_available = 1", (item['id'],))
        row = cursor.fetchone()
        if not row:
            return jsonify({'error': f"Item {item['name']} is unavailable or doesn't exist"}), 400
            
        price = row[0]
        qty = int(item['quantity'])
        total_amount += (price * qty)
        items_str += f"{item['id']}:{qty},"
        
    try:
        # Call place_order procedure
        # Arguments: p_user_id, p_items_str, p_total_amount, p_payment_method, p_out_order_id
        out_order_id = cursor.var(oracledb.NUMBER)
        cursor.callproc('place_order', [
            session['user_id'], 
            items_str, 
            total_amount, 
            payment_method, 
            out_order_id
        ])
        
        order_id = out_order_id.getvalue()
        
        return jsonify({
            'success': True, 
            'message': 'Order placed successfully', 
            'order_id': order_id
        })
    except oracledb.Error as e:
        error_obj, = e.args
        return jsonify({'error': f'Database error: {error_obj.message}'}), 500
    finally:
        cursor.close()

@orders_bp.route('/orders', methods=['GET'])
def view_orders():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    cursor = g.db.cursor()
    
    if session.get('role') == 'admin':
        # Admin sees all orders
        cursor.execute("""
            SELECT o.id, o.order_date, o.status, o.total_amount, u.username
            FROM Orders o
            JOIN Users u ON o.user_id = u.id
            ORDER BY o.order_date DESC
        """)
    else:
        # Student sees their own
        cursor.execute("""
            SELECT id, order_date, status, total_amount 
            FROM Orders 
            WHERE user_id = :1
            ORDER BY order_date DESC
        """, (session['user_id'],))
        
    orders = dictfetchall(cursor)
    cursor.close()
    
    return render_template('order.html', orders=orders)

@orders_bp.route('/order/<int:id>', methods=['GET'])
def order_detail(id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    cursor = g.db.cursor()
    
    # Check ownership
    cursor.execute("SELECT user_id, status, total_amount, order_date FROM Orders WHERE id = :1", (id,))
    order = dictfetchone(cursor)
    
    if not order:
        flash('Order not found', 'danger')
        return redirect(url_for('orders.view_orders'))
        
    if session.get('role') != 'admin' and order['user_id'] != session['user_id']:
        flash('Unauthorized', 'danger')
        return redirect(url_for('orders.view_orders'))
        
    cursor.execute("""
        SELECT oi.quantity, oi.price_at_time, m.name
        FROM OrderItems oi
        JOIN MenuItems m ON oi.item_id = m.id
        WHERE oi.order_id = :1
    """, (id,))
    items = dictfetchall(cursor)
    cursor.close()
    
    # Provide a JSON response if requested via AJAX, otherwise a template (we'll just use a simple modal/page)
    # Actually, the requirement says "GET /order/<id> (order detail)". Let's return JSON for simplicity and render it in frontend.
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'order': order, 'items': items})
        
    return render_template('order_detail.html', order=order, items=items, order_id=id)

@orders_bp.route('/order/<int:id>/cancel', methods=['POST'])
def cancel_order(id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
        
    cursor = g.db.cursor()
    cursor.execute("SELECT user_id, status FROM Orders WHERE id = :1", (id,))
    order = cursor.fetchone()
    
    if not order:
        return jsonify({'error': 'Order not found'}), 404
        
    user_id, status = order
    
    if session.get('role') != 'admin' and user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 401
        
    if status != 'Pending' and status != 'Confirmed':
        return jsonify({'error': 'Order cannot be cancelled'}), 400
        
    try:
        cursor.callproc('cancel_order', [id])
        return jsonify({'success': True, 'message': 'Order cancelled'})
    except oracledb.Error as e:
        error_obj, = e.args
        return jsonify({'error': f'Database error: {error_obj.message}'}), 500
    finally:
        cursor.close()
