from flask import Flask, render_template, request, redirect, flash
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

def handle_login(request):
    username = request.form['username']  # this can be username or email
    password = request.form['password']

    db = None
    try:
        db = get_db_connection()
        cursor = db.cursor()
        # Query for matching username/email and password
        query = """
            SELECT * FROM redblueboxmembers 
            WHERE (username = %s OR email = %s) AND password = %s
        """
        cursor.execute(query, (username, username, password))
        result = cursor.fetchone()

        if result:
            # Login successful
            return redirect('/service')  # or wherever you want to go
        else:
            # Invalid login
            flash('invalid_login')
            return redirect('/login')

    except Exception as e:
        print("Database error:", e)
        flash('db_error')
        return redirect('/login')
    finally:
        if db:
            db.close()
