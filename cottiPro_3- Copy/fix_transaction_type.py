# This script fixes the routes.py file to properly handle deposit, withdraw, and transfer form submissions
# Run this script to apply the fix

import re

# Read the routes.py file
with open('routes.py', 'r') as f:
    content = f.read()

# Define the old code pattern (the first occurrence in assets route)
old_code = '''    top_coins = fetch_market_data(per_page=10, use_cache=True)
    
    if withdraw_form.validate_on_submit():
        amount = float(withdraw_form.amount.data)
        wallet = Wallet.query.filter_by(user_id=current_user.id).first()
        if not wallet:
            wallet = Wallet(user_id=current_user.id, balance=0.0, address=DEFAULT_USDT_ADDRESS, network=DEFAULT_NETWORK)
            db.session.add(wallet)
            db.session.commit()
        if wallet.balance >= amount:
            wallet.balance -= amount
            transaction = Transaction(user_id=current_user.id, symbol='USD', type='withdraw', quantity=amount, price=0.0, status='pending')
            db.session.add(transaction)
            db.session.commit()
            flash('Withdrawal request initiated. Pending admin approval.', 'info')
        else:
            flash('Insufficient balance', 'danger')
        return redirect(url_for('main.assets'))

    if deposit_form.validate_on_submit():
        amount = float(deposit_form.amount.data)
        wallet = Wallet.query.filter_by(user_id=current_user.id).first()
        if not wallet:
            wallet = Wallet(user_id=current_user.id, balance=0.0, address=DEFAULT_USDT_ADDRESS, network=DEFAULT_NETWORK)
            db.session.add(wallet)
        transaction = Transaction(user_id=current_user.id, symbol='USD', type='deposit', quantity=amount, price=0.0, status='pending')
        db.session.add(transaction)
        db.session.commit()
        flash('Deposit request initiated. Pending admin approval.', 'info')
        return redirect(url_for('main.assets'))

    if transfer_form.validate_on_submit():'''

# Define the new code
new_code = '''    top_coins = fetch_market_data(per_page=10, use_cache=True)
    
    # Get the submit button value to determine which form was submitted
    submit_value = request.form.get('submit', '')
    
    # Process Withdraw form
    if submit_value == 'Withdraw' and withdraw_form.validate():
        amount = float(withdraw_form.amount.data)
        wallet = Wallet.query.filter_by(user_id=current_user.id).first()
        if not wallet:
            wallet = Wallet(user_id=current_user.id, balance=0.0, address=DEFAULT_USDT_ADDRESS, network=DEFAULT_NETWORK)
            db.session.add(wallet)
            db.session.commit()
        if wallet.balance >= amount:
            wallet.balance -= amount
            transaction = Transaction(user_id=current_user.id, symbol='USD', type='withdraw', quantity=amount, price=0.0, status='pending')
            db.session.add(transaction)
            db.session.commit()
            flash('Withdrawal request initiated. Pending admin approval.', 'info')
        else:
            flash('Insufficient balance', 'danger')
        return redirect(url_for('main.assets'))

    # Process Deposit form
    if submit_value == 'Deposit' and deposit_form.validate():
        amount = float(deposit_form.amount.data)
        wallet = Wallet.query.filter_by(user_id=current_user.id).first()
        if not wallet:
            wallet = Wallet(user_id=current_user.id, balance=0.0, address=DEFAULT_USDT_ADDRESS, network=DEFAULT_NETWORK)
            db.session.add(wallet)
        transaction = Transaction(user_id=current_user.id, symbol='USD', type='deposit', quantity=amount, price=0.0, status='pending')
        db.session.add(transaction)
        db.session.commit()
        flash('Deposit request initiated. Pending admin approval.', 'info')
        return redirect(url_for('main.assets'))

    # Process Transfer form
    if submit_value == 'Transfer' and transfer_form.validate():'''

# Replace the first occurrence
if old_code in content:
    new_content = content.replace(old_code, new_code, 1)
    with open('routes.py', 'w') as f:
        f.write(new_content)
    print("Fix applied successfully!")
else:
    print("Could not find the exact code pattern. The file may have already been fixed or the code is different.")
    print("Please manually check the routes.py file.")
