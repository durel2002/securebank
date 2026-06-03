# SecureBank Lab Setup (Flask)

## Install & Run
pip install -r requirements.txt
python seed.py
python run.py

## Default Credentials
admin       / password123
john.doe    / bank2024
alice.smith / alice1234
bob.jones   / qwerty99

## Intentional Vulnerabilities (Lab Use Only)
- DEBUG=True (Werkzeug interactive debugger exposed)
- CSRF protection disabled
- XSS on transfer memo field (|safe filter)
- IDOR on transfer (no account ownership check)
- MD5 password hashing (no salt)
- Session cookie not HttpOnly
- PII exposed in plain cookie
- Unauthenticated session debug endpoint at /debug/session/
- Sensitive customer data in world-readable flat file
- Hardcoded weak SECRET_KEY
- Information disclosure in HTML comment
