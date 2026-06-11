# This script fixes the routes.py file
import re

# Read the current broken file
with open('routes.py', 'r') as f:
    content = f.read()

# Fix the send_email function - it has broken indentation
old_send_email = '''    try:
        msg = MIMEMultipart()
        msg['From'] = f"{mail_from_name} <{mail_from_email}>"
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body_html, 'html'))
        
        server = smtplib.SMTP(mail_server, mail_port)
        if mail_use_tls:
        except smtplib.SMTPException as e:
        server.login(mail_username, mail_password)
        server.sendmail(mail_from_email, to_email, msg.as_string())
        server.quit()
        return True, None
    except smtplib.SMTPAuthenticationError as e:
        error_msg = f"Email authentication failed. Please check your email credentials. Error: {str(e)}"
        print(f"Email Auth Error: {error_msg}")
        return False, error_msg
        error_msg = f"SMTP error occurred: {str(e)}"
        print(f"SMTP Error: {error_msg}")
        return False, error_msg
    except Exception as e:
        error_msg = f"Error sending email: {str(e)}"
        print(f"Email Error: {error_msg}")
        return False, error_msg'''

new_send_email = '''    try:
        msg = MIMEMultipart()
        msg['From'] = f"{mail_from_name} <{mail_from_email}>"
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body_html, 'html'))
        
        server = smtplib.SMTP(mail_server, mail_port)
        if mail_use_tls:
            server.starttls()
        server.login(mail_username, mail_password)
        server.sendmail(mail_from_email, to_email, msg.as_string())
        server.quit()
        return True, None
    except smtplib.SMTPAuthenticationError as e:
        error_msg = f"Email authentication failed. Please check your email credentials. Error: {str(e)}"
        print(f"Email Auth Error: {error_msg}")
        return False, error_msg
    except smtplib.SMTPException as e:
        error_msg = f"SMTP error occurred: {str(e)}"
        print(f"SMTP Error: {error_msg}")
        return False, error_msg
    except Exception as e:
        error_msg = f"Error sending email: {str(e)}"
        print(f"Email Error: {error_msg}")
        return False, error_msg'''

content = content.replace(old_send_email, new_send_email)

# Now add submit_value handling to assets route
# Find and replace the assets route form handling
old_assets = '''    top_coins = fetch_market_data(per_page=10, use_cache=True)
    
    if withdraw_form.validate_on_submit():'''

new_assets = '''    top_coins = fetch_market_data(per_page=10, use_cache=True)
    
    # Get the submit button value to determine which form was submitted
    submit_value = request.form.get('submit', '')
    
    # Process Withdraw form
    if submit_value == 'Withdraw' and withdraw_form.validate():'''

content = content.replace(old_assets, new_assets)

# Also fix deposit form handling
old_deposit = '''    if deposit_form.validate_on_submit():
        amount = deposit_form.amount.data'''

new_deposit = '''    # Process Deposit form
    if submit_value == 'Deposit' and deposit_form.validate():
        amount = float(deposit_form.amount.data)'''

content = content.replace(old_deposit, new_deposit)

# Fix transfer form handling
old_transfer = '''    if transfer_form.validate_on_submit():
        recipient_email = transfer_form.recipient_email.data
        amount = transfer_form.amount.data'''

new_transfer = '''    # Process Transfer form  
    if submit_value == 'Transfer' and transfer_form.validate():
        recipient_email = transfer_form.recipient_email.data
        amount = float(transfer_form.amount.data)'''

content = content.replace(old_transfer, new_transfer)

# Add email notification for deposit
old_deposit_commit = '''        transaction = Transaction(user_id=current_user.id, symbol='USD', type='deposit', quantity=amount, price=0.0, status='pending')
        db.session.add(transaction)
        db.session.commit()
        flash('Deposit request initiated. Pending admin approval.', 'info')
        return redirect(url_for('main.assets'))

    if transfer_form.validate_on_submit():'''

new_deposit_commit = '''        transaction = Transaction(user_id=current_user.id, symbol='USD', type='deposit', quantity=amount, price=0.0, status='pending')
        db.session.add(transaction)
        db.session.commit()
        
        # Send deposit email notification
        send_deposit_initiated_email(current_user, amount, DEFAULT_USDT_ADDRESS, DEFAULT_NETWORK)
        
        flash('Deposit request initiated. Pending admin approval.', 'info')
        return redirect(url_for('main.assets'))

    # Process Transfer form
    if submit_value == 'Transfer' and transfer_form.validate():'''

content = content.replace(old_deposit_commit, new_deposit_commit)

# Add recipient_id and email for transfer
old_transfer_tx = '''                transaction = Transaction(user_id=current_user.id, symbol='USD', type='transfer', quantity=amount, price=0.0, status='pending')'''

new_transfer_tx = '''                transaction = Transaction(user_id=current_user.id, recipient_id=recipient.id, symbol='USD', type='transfer', quantity=amount, price=0.0, status='pending')'''

content = content.replace(old_transfer_tx, new_transfer_tx)

# Add email notification for transfer (after transaction creation)
old_transfer_commit = '''                db.session.add(transaction)
                db.session.commit()
                flash(f'Transfer to {recipient_email} initiated. Pending admin approval.', 'info')'''

new_transfer_commit = '''                db.session.add(transaction)
                db.session.commit()
                
                # Send transfer email notification
                subject = 'BitVista - Transfer Initiated'
                body = f"""<html>
<body>
    <h2>Transfer Initiated!</h2>
    <p>Hello,</p>
    <p>Your transfer request of <strong>${amount:.2f} USDT</strong> to {recipient_email} has been initiated and is pending admin approval.</p>
    <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 15px 0;">
        <p style="margin: 0;"><strong>Transfer Details:</strong></p>
        <p style="margin: 5px 0;">Amount: ${amount:.2f} USDT</p>
        <p style="margin: 5px 0;">Recipient: {recipient_email}</p>
    </div>
    <p>Once an admin approves the transfer, the funds will be transferred to the recipient.</p>
    <p>Thank you for using BitVista!</p>
    <p>Best regards,<br>The BitVista Team</p>
</body>
</html>"""
                send_email(current_user.email, subject, body)
                
                flash(f'Transfer to {recipient_email} initiated. Pending admin approval.', 'info')'''

content = content.replace(old_transfer_commit, new_transfer_commit)

# Write the fixed content
with open('routes.py', 'w') as f:
    f.write(content)

print("Routes.py fixed successfully!")
print("The app should now run. Please restart the Flask application.")
