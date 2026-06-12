# signup_templ.py
from flask import flash, redirect, request
import pymysql
import os

def get_db_connection():
    return pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', 'Pr@neeth@123'),
        database=os.environ.get('DB_NAME', 'redbluebox'),
        port=int(os.environ.get('DB_PORT', 3306))
    )

def handle_signup(request):
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    confirm_password = request.form['confirm_password']

    if password != confirm_password:
        flash('password_mismatch')
        return redirect('/signup')
    if '.edu' not in email:
        flash('not_student')
        return redirect('/signup')

    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor()
        sql = "INSERT INTO redblueboxmembers (username, email, password) VALUES (%s, %s, %s)"
        cursor.execute(sql, (username, email, password))
        db.commit()
        flash('signup_success')
        return redirect('/login')
    except pymysql.err.IntegrityError:
        flash('user_exist')
        return redirect('/signup')
    except pymysql.MySQLError as e:
        print("Database error:", e)
        flash('db_error')
        return redirect('/signup')
    finally:
        if db:
            db.close()
