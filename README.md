# SecureVault – Encrypted File Storage (Review Demo)

## Stack
- **Backend:** Python + Flask
- **Database:** MySQL via XAMPP (phpMyAdmin)
- **Encryption:** AES-256 via `cryptography` (Fernet)
- **Auth:** bcrypt password hashing + Flask sessions

---

## Setup Instructions

### 1. Start XAMPP
- Start **Apache** and **MySQL** from the XAMPP control panel.

### 2. Set Up the Database
- Open **phpMyAdmin** → `http://localhost/phpmyadmin`
- Click the **SQL** tab
- Paste the contents of `schema.sql` and click **Go**

### 3. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the App
```bash
python app.py
```
Visit `http://127.0.0.1:5000` in your browser.

---

## Project Structure
```
encrypted-storage/
├── app.py                  # Main Flask app (routes + logic)
├── schema.sql              # MySQL DB setup — run in phpMyAdmin
├── requirements.txt        # Python dependencies
├── uploads/                # Encrypted files stored here (.enc)
└── templates/
    ├── base.html           # Shared navbar + layout
    ├── login.html
    ├── register.html
    └── dashboard.html      # File listing + upload modal
```

---

## Features (Demo)
- ✅ User registration with bcrypt hashed passwords
- ✅ Login / logout with session management
- ✅ Per-user AES-256 encryption key (generated on registration)
- ✅ File upload → encrypted → saved as `.enc` file
- ✅ Dashboard showing all uploaded files with metadata
- ✅ File size, upload timestamp, encrypted status
