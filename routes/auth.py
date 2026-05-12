from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash
from .utils import dictfetchone

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cursor = g.db.cursor()
        cursor.execute("SELECT id, username, password_hash, role FROM Users WHERE username = :1", (username,))
        user = dictfetchone(cursor)
        cursor.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            if user['role'] == 'admin':
                return redirect(url_for('reports.dashboard'))
            else:
                return redirect(url_for('menu.view_menu'))
        else:
            flash('Invalid username or password', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        cursor = g.db.cursor()
        cursor.execute("SELECT id FROM Users WHERE username = :1", (username,))
        if cursor.fetchone() is not None:
            flash('Username already exists.', 'danger')
            cursor.close()
            return redirect(url_for('auth.register'))
            
        hashed_password = generate_password_hash(password)
        try:
            cursor.execute(
                "INSERT INTO Users (username, password_hash, role) VALUES (:1, :2, 'student')",
                (username, hashed_password)
            )
            g.db.commit()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            g.db.rollback()
            flash('An error occurred during registration.', 'danger')
        finally:
            cursor.close()
            
    return render_template('register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
