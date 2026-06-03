from flask import Blueprint, render_template, redirect, url_for, flash, request, make_response, jsonify, session
from flask_login import login_user, logout_user, login_required, current_user
from .models import db, User, Account, Transaction, Statement
from .forms import LoginForm, TransferForm
from datetime import datetime

bank = Blueprint('bank', __name__)

@bank.route('/')
def index():
    return redirect(url_for('bank.login'))

@bank.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('bank.dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        # VULN: No rate limiting or lockout on failed attempts
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            response = make_response(redirect(url_for('bank.dashboard')))
            # VULN: PII in non-HttpOnly cookie
            response.set_cookie('username', username)
            return response
        else:
            flash('Login Unsuccessful. Please check username and password', 'danger')
    return render_template('login.html', form=form)

@bank.route('/dashboard')
@login_required
def dashboard():
    accounts = current_user.accounts
    account_ids = [acc.id for acc in accounts]
    # Fetch last 8 transactions across all their accounts
    transactions = Transaction.query.filter(Transaction.account_id.in_(account_ids)).order_by(Transaction.date.desc()).limit(8).all()
    return render_template('dashboard.html', accounts=accounts, transactions=transactions)

@bank.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer():
    form = TransferForm()
    # VULN: IDOR — user can transfer from any account (populating from all accounts in DB)
    all_accounts = Account.query.all()
    form.from_account.choices = [(acc.id, f"{acc.user.username} - {acc.account_type} ({acc.account_number})") for acc in all_accounts]
    form.to_account.choices = [(acc.id, f"{acc.user.username} - {acc.account_type} ({acc.account_number})") for acc in all_accounts]

    if form.validate_on_submit():
        # VULN: CSRF not validated (WTF_CSRF_ENABLED=False)
        from_acc = Account.query.get(form.from_account.data)
        to_acc = Account.query.get(form.to_account.data)
        amount = float(form.amount.data)
        note = form.note.data

        if from_acc and to_acc and amount > 0:
            from_acc.balance -= amount
            to_acc.balance += amount

            t1 = Transaction(account_id=from_acc.id, merchant=f"Transfer to {to_acc.account_number}", amount=-amount, note=note)
            t2 = Transaction(account_id=to_acc.id, merchant=f"Transfer from {from_acc.account_number}", amount=amount, note=note)

            db.session.add(t1)
            db.session.add(t2)
            db.session.commit()

            flash('Transfer complete!', 'success')
            # Pass the raw note field into template context as note_html
            return render_template('transfer.html', form=form, note_html=note)

    return render_template('transfer.html', form=form)

@bank.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@bank.route('/statements')
@login_required
def statements():
    account_ids = [acc.id for acc in current_user.accounts]
    user_statements = Statement.query.filter(Statement.account_id.in_(account_ids)).all()
    return render_template('statements.html', statements=user_statements)

@bank.route('/debug/session')
# VULN: Unauthenticated endpoint exposes raw session data
def debug_session():
    return jsonify(dict(session))

@bank.route('/logout')
def logout():
    logout_user()
    response = make_response(redirect(url_for('bank.login')))
    response.set_cookie('username', '', expires=0)
    return response

@bank.route('/ransom')
def ransom():
    return render_template('ransom_note.html')
