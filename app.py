from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from cryptography.fernet import Fernet
import mysql.connector
import bcrypt
import os
import base64

app = Flask(__name__)
app.secret_key = 'your_secret_key_change_this'
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)   

# ─── DB CONNECTION ────────────────────────────
# ─── DB CONNECTION ────────────────────────────────────────────────────────────
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",         # XAMPP default has no password
        database="encrypted_storage"
    )

# ─── ENCRYPTION HELPERS ───────────────────────────────────────────────────────
def generate_key():
    return Fernet.generate_key()

def encrypt_file(data: bytes, key: bytes) -> bytes:
    return Fernet(key).encrypt(data)

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return redirect(url_for('login'))

# ── Register ──
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password'].encode()
        hashed   = bcrypt.hashpw(password, bcrypt.gensalt())
        enc_key  = generate_key()  # unique encryption key per user

        try:
            db  = get_db()
            cur = db.cursor()
            cur.execute(
                "INSERT INTO users (username, password_hash, enc_key) VALUES (%s, %s, %s)",
                (username, hashed.decode(), enc_key.decode())
            )
            db.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Username already exists.', 'danger')
        finally:
            db.close()

    return render_template('register.html')

# ── Login ──
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password'].encode()

        db  = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        db.close()

        if user and bcrypt.checkpw(password, user['password_hash'].encode()):
            session['user_id']  = user['id']
            session['username'] = user['username']
            session['enc_key']  = user['enc_key']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')

# ── Logout ──
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ── Dashboard (file listing) ──
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    db  = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM files WHERE user_id = %s ORDER BY uploaded_at DESC",
        (session['user_id'],)
    )
    files = cur.fetchall()
    db.close()
    return render_template('dashboard.html', files=files, username=session['username'])

# ── Upload ──
@app.route('/upload', methods=['POST'])
def upload():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    file = request.files.get('file')
    if not file or file.filename == '':
        flash('No file selected.', 'warning')
        return redirect(url_for('dashboard'))

    filename     = secure_filename(file.filename)
    file_data    = file.read()
    enc_key      = session['enc_key'].encode()
    encrypted    = encrypt_file(file_data, enc_key)

    # Save encrypted file to disk
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{session['user_id']}_{filename}.enc")
    with open(save_path, 'wb') as f:
        f.write(encrypted)

    # Save metadata to DB
    db  = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO files (user_id, original_name, stored_name, file_size) VALUES (%s, %s, %s, %s)",
        (session['user_id'], filename, os.path.basename(save_path), len(file_data))
    )
    db.commit()
    db.close()

    flash(f'"{filename}" uploaded and encrypted successfully!', 'success')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
