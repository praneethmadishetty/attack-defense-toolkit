# signup_templ.py
from flask import flash, redirect, request
import pymysql

# MySQL Database Configuration
db = pymysql.connect(
    host='localhost',
    user='root',
    password='Pr@neeth@123',
    database='redbluebox'
)

def handle_signup(request):
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']
    confirm_password = request.form['confirm_password']

    if password != confirm_password:
        flash('password_mismatch')
        return redirect('/signup')
    if '.edu' not in email :
        flash('not_student')
        return redirect('/signup')

    try:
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
