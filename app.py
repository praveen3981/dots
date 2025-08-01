# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3
import random

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Replace this with a strong secret in production

# ---------------- Home ----------------
@app.route('/')
def home():
    if 'username' not in session:
        return redirect('/login')
    
    stories = [
        {"username": "Sam", "image": "/static/images/samira.jpg", "is_video": False},
        {"username": "You", "image": "/static/images/you.jpg", "is_video": True}
    ]
    return render_template("home.html", stories=stories)

# ---------------- Signup ----------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        contact = request.form['contact']
        password = request.form['password']

        email = contact if '@' in contact else ''
        phone = contact if '@' not in contact else ''

        conn = sqlite3.connect('posts.db')
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, email, phone, password) VALUES (?, ?, ?, ?)",
                           (username, email, phone, password))
            conn.commit()
        except sqlite3.IntegrityError:
            return "❌ Username already exists!"
        finally:
            conn.close()
        return redirect('/login')
    return render_template("signup.html")

# ---------------- Login ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('posts.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['username'] = username
            return redirect('/')
        else:
            return "❌ Invalid username or password."
    return render_template("login.html")

# ---------------- Logout ----------------
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/login')

# ---------------- Chat ----------------
@app.route('/chat')
def chat():
    if 'username' not in session:
        return redirect('/login')

    conn = sqlite3.connect('posts.db')
    cursor = conn.cursor()
    cursor.execute("SELECT sender, content, timestamp FROM messages ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()

    messages = [{"sender": row[0], "content": row[1], "timestamp": row[2]} for row in rows]
    return render_template("chat.html", messages=messages)

# ---------------- Send Chat Message ----------------
@app.route('/send_message', methods=['POST'])
def send_message():
    if 'username' not in session:
        return jsonify(status="unauthorized")

    sender = session['username']
    content = request.form.get('content')

    if sender and content:
        conn = sqlite3.connect('posts.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO messages (sender, content) VALUES (?, ?)", (sender, content))
        conn.commit()
        conn.close()
        return jsonify(status="ok")
    return jsonify(status="error")

# ---------------- Run the App ----------------
if __name__ == '__main__':
    app.run(debug=True)
