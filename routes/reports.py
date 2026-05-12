from flask import Blueprint, render_template, g
from .utils import require_role, dictfetchall

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/admin/dashboard')
@require_role('admin')
def dashboard():
    cursor = g.db.cursor()
    
    # Get today's revenue and total orders
    cursor.execute("""
        SELECT SUM(total_amount) as today_revenue, COUNT(id) as today_orders
        FROM Orders
        WHERE TRUNC(order_date) = TRUNC(SYSDATE) AND status != 'Cancelled'
    """)
    row = cursor.fetchone()
    today_revenue = row[0] or 0
    today_orders = row[1] or 0
    
    # Get low stock count
    cursor.execute("SELECT COUNT(*) FROM low_stock_view")
    low_stock_count = cursor.fetchone()[0] or 0
    
    cursor.close()
    
    return render_template('admin/dashboard.html', 
                           today_revenue=today_revenue,
                           today_orders=today_orders,
                           low_stock_count=low_stock_count)

@reports_bp.route('/admin/reports')
@require_role('admin')
def view_reports():
    cursor = g.db.cursor()
    
    # Daily Sales Summary
    cursor.execute("SELECT TO_CHAR(sale_date, 'YYYY-MM-DD') as sale_date, total_orders, total_revenue FROM daily_sales_summary ORDER BY sale_date")
    daily_sales = dictfetchall(cursor)
    
    # Popular Items
    cursor.execute("SELECT item_name, total_quantity_ordered FROM popular_items_view")
    popular_items = dictfetchall(cursor)
    
    # Low Stock Alerts
    cursor.execute("SELECT * FROM low_stock_view")
    low_stock = dictfetchall(cursor)
    
    cursor.close()
    
    return render_template('admin/reports.html', 
                           daily_sales=daily_sales,
                           popular_items=popular_items,
                           low_stock=low_stock)
