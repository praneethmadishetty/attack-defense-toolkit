from flask import Flask, render_template, request, redirect, flash
import pymysql

# MySQL connection
db = pymysql.connect(
    host='localhost',
    user='root',
    password='Pr@neeth@123',
    database='redbluebox'
)

def handle_login(request):
    username = request.form['username']  # this can be username or email
    password = request.form['password']

    try:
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
