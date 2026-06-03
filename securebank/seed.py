import os
from app import create_app
from app.models import db, User, Account, Transaction, Statement
from datetime import datetime, timedelta
import random

def seed_db():
    app = create_app()
    with app.app_context():
        db.create_all()

        # Users
        users_data = [
            ('admin', 'password123', 'Administrator', 'admin@securebank.local', '555-0100', '123 Admin St', 'Jan 2020'),
            ('john.doe', 'bank2024', 'John Doe', 'john.doe@securebank.local', '555-0101', '456 Oak Ave', 'Mar 2021'),
            ('alice.smith', 'alice1234', 'Alice Smith', 'alice.smith@securebank.local', '555-0102', '789 Pine Rd', 'Jun 2022'),
            ('bob.jones', 'qwerty99', 'Bob Jones', 'bob.jones@securebank.local', '555-0103', '321 Maple Dr', 'Sep 2023')
        ]

        for username, password, full_name, email, phone, address, member_since in users_data:
            user = User.query.filter_by(username=username).first()
            if not user:
                user = User(username=username, full_name=full_name, email=email, phone=phone, address=address, member_since=member_since)
                user.set_password(password)
                db.session.add(user)

        db.session.commit()

        # Accounts
        john = User.query.filter_by(username='john.doe').first()
        alice = User.query.filter_by(username='alice.smith').first()
        bob = User.query.filter_by(username='bob.jones').first()

        accounts_data = [
            (john.id, 'Checking', '****4821', 12450.00),
            (john.id, 'Savings', '****9034', 28750.50),
            (john.id, 'Credit', '****1177', -1340.00),
            (alice.id, 'Checking', '****3302', 5200.00),
            (alice.id, 'Savings', '****7741', 15000.00),
            (bob.id, 'Checking', '****6618', 870.25)
        ]

        for user_id, acc_type, acc_num, balance in accounts_data:
            acc = Account.query.filter_by(account_number=acc_num).first()
            if not acc:
                acc = Account(user_id=user_id, account_type=acc_type, account_number=acc_num, balance=balance)
                db.session.add(acc)

        db.session.commit()

        # Transactions & Statements
        merchants = ['Amazon', 'Netflix', 'Shell Gas', 'Whole Foods', 'Starbucks', 'Payroll Deposit', 'Rent Payment', 'Insurance Co.', 'ATM Withdrawal', 'Apple Store']
        months = ['January 2024', 'February 2024', 'March 2024', 'April 2024', 'May 2024', 'June 2024']

        all_accounts = Account.query.all()
        for acc in all_accounts:
            # Transactions (at least 8 per account)
            existing_t_count = Transaction.query.filter_by(account_id=acc.id).count()
            if existing_t_count < 8:
                for i in range(8 - existing_t_count):
                    merchant = random.choice(merchants)
                    amount = random.uniform(-500, -10) if 'Deposit' not in merchant else random.uniform(1000, 3000)
                    date = datetime.now() - timedelta(days=random.randint(1, 180))
                    t = Transaction(account_id=acc.id, merchant=merchant, amount=amount, date=date, status='Completed', note='Standard transaction')
                    db.session.add(t)

            # Statements
            for month in months:
                stmt = Statement.query.filter_by(account_id=acc.id, month=month).first()
                if not stmt:
                    file_name = f"{month.lower().replace(' ', '')}.pdf"
                    stmt = Statement(account_id=acc.id, month=month, file_path=f"/var/www/bank/statements/{file_name}")
                    db.session.add(stmt)

        db.session.commit()

        # Vulnerable flat file
        # Creating directory if it doesn't exist (simulating /var/www/bank)
        # In this environment, we might not have permission for /var/www, so we use a local path if needed
        flat_file_path = '/var/www/bank/customer_emails.txt'
        try:
            os.makedirs(os.path.dirname(flat_file_path), exist_ok=True)
        except PermissionError:
            flat_file_path = os.path.abspath('./var/www/bank/customer_emails.txt')
            os.makedirs(os.path.dirname(flat_file_path), exist_ok=True)

        with open(flat_file_path, 'w') as f:
            # VULN: Sensitive customer data written to world-readable flat file
            # Sorted by name as in the prompt
            customers = [
                ('Alice Smith', 'alice.smith@securebank.local', 5200.00),
                ('Bob Jones', 'bob.jones@securebank.local', 870.25),
                ('John Doe', 'john.doe@securebank.local', 12450.00)
            ]
            for name, email, balance in customers:
                f.write(f"Customer: {name}  | Email: {email}  | Balance: ${balance:.2f}\n")

        print("Database seeded successfully!")
        print("Vulnerable file created at /var/www/bank/customer_emails.txt")

if __name__ == '__main__':
    seed_db()
