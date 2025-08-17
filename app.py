from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secretkey123"
app.config['UPLOAD_FOLDER'] = 'static/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

DB_FILE = 'campus_lost_found.db'

# ----------------- Database Setup -----------------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            description TEXT,
            category TEXT,
            location TEXT,
            date TEXT,
            photo TEXT,
            email TEXT,
            pin TEXT,
            status TEXT,
            type TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ----------------- Helper -----------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ----------------- Routes -----------------
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/lost')
def lost():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Only show items that are still lost
    c.execute("SELECT * FROM items WHERE type='lost'")
    items = c.fetchall()
    conn.close()
    return render_template('lost.html', items=items)

@app.route('/found')
def found():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Only show items that are still unclaimed
    c.execute("SELECT * FROM items WHERE type='found'")
    items = c.fetchall()
    conn.close()
    return render_template('found.html', items=items)

@app.route('/form_lost')
def form_lost():
    return render_template('form_lost.html')

@app.route('/form_found')
def form_found():
    return render_template('form_found.html')

# ----------------- Submit Lost -----------------
@app.route('/submit_lost', methods=['POST'])
def submit_lost():
    name = request.form['name']
    description = request.form['description']
    category = request.form['category']
    location = request.form['location']
    date = request.form['date']
    email = request.form['email']
    pin = request.form['pin']
    photo_file = request.files.get('photo')
    filename = None
    if photo_file and allowed_file(photo_file.filename):
        filename = secure_filename(photo_file.filename)
        photo_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO items (name, description, category, location, date, photo, email, pin, status, type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, description, category, location, date, filename, email, pin, 'Still Lost', 'lost'))
    conn.commit()
    conn.close()
    flash("Lost item reported successfully!", "success")
    return redirect(url_for('lost'))

# ----------------- Submit Found -----------------
@app.route('/submit_found', methods=['POST'])
def submit_found():
    name = request.form['name']
    description = request.form['description']
    category = request.form['category']
    location = request.form['location']
    date = request.form['date']
    email = request.form['email']
    photo_file = request.files.get('photo')
    filename = None
    if photo_file and allowed_file(photo_file.filename):
        filename = secure_filename(photo_file.filename)
        photo_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO items (name, description, category, location, date, photo, email, pin, status, type)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, description, category, location, date, filename, email, '', 'Unclaimed', 'found'))
    conn.commit()
    conn.close()
    flash("Found item reported successfully!", "success")
    return redirect(url_for('found'))

# ----------------- Claim / Update Item -----------------
@app.route('/update', methods=['GET', 'POST'])
def update():
    if request.method == 'POST':
        pin = request.form['pin']
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        # Check lost items first
        c.execute("SELECT * FROM items WHERE pin=? AND type='lost'", (pin,))
        lost_item = c.fetchone()

        # If not found, check found items
        if not lost_item:
            c.execute("SELECT * FROM items WHERE pin=? AND type='found'", (pin,))
            found_item = c.fetchone()
        else:
            found_item = None

        # Delete item if found
        if lost_item or found_item:
            item_id = lost_item[0] if lost_item else found_item[0]
            c.execute("DELETE FROM items WHERE id=?", (item_id,))
            conn.commit()
            conn.close()
            flash("Item claimed successfully! It has been removed.", "success")
            return redirect(url_for('home'))
        else:
            conn.close()
            flash("Invalid PIN! No item found.", "error")
            return redirect(url_for('update'))

    return render_template('update.html')

if __name__ == '__main__':
    app.run(debug=True)
