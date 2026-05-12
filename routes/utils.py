from functools import wraps
from flask import session, redirect, url_for, flash, g

def require_role(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('auth.login'))
            if session.get('role') != role:
                flash('You do not have permission to access this page.', 'danger')
                return redirect(url_for('menu.view_menu'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def get_dict_cursor(conn):
    cursor = conn.cursor()
    # OracleDB allows setting rowfactory to return dictionaries
    # But it must be done after execute, or we can just zip columns.
    # Alternatively, setting outconverter is possible, but let's use a simpler zip approach
    return cursor

def dictfetchall(cursor):
    """Returns all rows from a cursor as a dict"""
    columns = [col[0].lower() for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

def dictfetchone(cursor):
    """Returns one row from a cursor as a dict"""
    columns = [col[0].lower() for col in cursor.description]
    row = cursor.fetchone()
    if row:
        return dict(zip(columns, row))
    return None
