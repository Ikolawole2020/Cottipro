from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from forms import ForgotPasswordForm, RegistrationForm, LoginForm, TradeForm, AdminEditForm, WithdrawForm, DepositForm, TransferForm, PriceAlertForm, TwoFactorSetupForm, TwoFactorVerifyForm, APIKeyForm, KYCSubmitForm, FiatDepositForm, FiatWithdrawForm
from flask import session

import random
import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import pyotp

from flask_login import login_required, current_user, login_user, logout_user
from extensions import db
from models import User, Wallet, Asset, Transaction, PriceAlert
import requests
from datetime import datetime

# Create blueprints
main = Blueprint('main', __name__)
auth = Blueprint('auth', __name__)
admin = Blueprint('admin', __name__)

# Default USDT wallet address for deposits
DEFAULT_USDT_ADDRESS = '0xdAa592adeb17d3eD62C4607C2f5bCC6B6133EC84'
DEFAULT_NETWORK = 'TRC-20'

# Cache for market data
_market_cache = {
    'data': None,
    'timestamp': 0,
    'total_market_cap': 0,
    'total_volume': 0,
    'btc_dominance': 0,
    'market_cap_change': 2.5,
    'volume_change': 1.2,
    'btc_dominance_change': 0.0
}
CACHE_DURATION = 300  # 5 minutes cache

# Default coin data for fallback
DEFAULT_COINS = [
    {'id': 'bitcoin', 'symbol': 'btc', 'name': 'Bitcoin', 'image': 'https://assets.coingecko.com/coins/images/1/large/bitcoin.png', 'current_price': 45000, 'market_cap': 850000000000, 'total_volume': 25000000000, 'price_change_percentage_24h': 2.5},
    {'id': 'ethereum', 'symbol': 'eth', 'name': 'Ethereum', 'image': 'https://assets.coingecko.com/coins/images/279/large/ethereum.png', 'current_price': 2500, 'market_cap': 300000000000, 'total_volume': 15000000000, 'price_change_percentage_24h': 1.8},
    {'id': 'tether', 'symbol': 'usdt', 'name': 'Tether', 'image': 'https://assets.coingecko.com/coins/images/325/large/Tether.png', 'current_price': 1.0, 'market_cap': 95000000000, 'total_volume': 45000000000, 'price_change_percentage_24h': 0.01},
    {'id': 'binancecoin', 'symbol': 'bnb', 'name': 'BNB', 'image': 'https://assets.coingecko.com/coins/images/825/large/bnb-icon2_2x.png', 'current_price': 320, 'market_cap': 48000000000, 'total_volume': 1200000000, 'price_change_percentage_24h': -0.5},
    {'id': 'solana', 'symbol': 'sol', 'name': 'Solana', 'image': 'https://assets.coingecko.com/coins/images/4128/large/solana.png', 'current_price': 105, 'market_cap': 45000000000, 'total_volume': 2500000000, 'price_change_percentage_24h': 3.2},
    {'id': 'ripple', 'symbol': 'xrp', 'name': 'XRP', 'image': 'https://assets.coingecko.com/coins/images/44/large/xrp-symbol-white-128.png', 'current_price': 0.62, 'market_cap': 33000000000, 'total_volume': 1500000000, 'price_change_percentage_24h': -1.2},
    {'id': 'usd-coin', 'symbol': 'usdc', 'name': 'USD Coin', 'image': 'https://assets.coingecko.com/coins/images/6319/large/usdc.png', 'current_price': 1.0, 'market_cap': 26000000000, 'total_volume': 5000000000, 'price_change_percentage_24h': 0.0},
    {'id': 'cardano', 'symbol': 'ada', 'name': 'Cardano', 'image': 'https://assets.coingecko.com/coins/images/975/large/cardano.png', 'current_price': 0.55, 'market_cap': 19000000000, 'total_volume': 500000000, 'price_change_percentage_24h': 1.5},
    {'id': 'avalanche-2', 'symbol': 'avax', 'name': 'Avalanche', 'image': 'https://assets.coingecko.com/coins/images/12559/large/Avalanche_Circle_RedWhite_Trans.png', 'current_price': 38, 'market_cap': 14000000000, 'total_volume': 800000000, 'price_change_percentage_24h': 4.1},
    {'id': 'dogecoin', 'symbol': 'doge', 'name': 'Dogecoin', 'image': 'https://assets.coingecko.com/coins/images/5/large/dogecoin.png', 'current_price': 0.085, 'market_cap': 12000000000, 'total_volume': 600000000, 'price_change_percentage_24h': -2.3}
]


def safe_market_data(market_data):
    """Sanitize market data to prevent NoneType errors in templates. Fixes TypeError root cause."""
    sanitized = []
    for coin in market_data:
        
        # Fix None price_change_percentage_24h (CRITICAL: primary error cause)
        safe_coin['price_change_percentage_24h'] = safe_coin.get('price_change_percentage_24h') or 0.0
        # Safe defaults for other template fields
        safe_coin['current_price'] = safe_coin.get('current_price') or 0.0
        safe_coin['symbol'] = safe_coin.get('symbol', 'UNK')
        safe_coin['name'] = safe_coin.get('name', 'Unknown')
        safe_coin['image'] = safe_coin.get('image', 'https://assets.coingecko.com/coins/images/1/large/bitcoin.png')
        sanitized.append(safe_coin)
    return sanitized


def fetch_market_data(per_page=100, page=1, use_cache=True):
    """Fetch market data from CoinGecko with caching and fallback to default data"""
    global _market_cache
    current_time = time.time()
    
    # Check if cache is valid
    if use_cache and _market_cache['data'] is not None:
        """Get cached market statistics"""
            return _market_cache['data'][:per_page]
    
    # Try to fetch from API with retry logic
    max_retries = 3
    last_error = None
    
    for attempt in range(max_retries):
        global _market_cache
            response = requests.get(
                f'https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page={per_page}&page={page}',
                timeout=10
            )
            
            if response.status_code == 200:
        return {
                if data and len(data) > 0:
            'total_market_cap': _market_cache.get('total_market_cap', 0),
                    total_market_cap = sum(coin.get('market_cap', 0) for coin in data)
                    total_volume = sum(coin.get('total_volume', 0) for coin in data)
                    btc_data = next((coin for coin in data if coin.get('id') == 'bitcoin'), None)
                    btc_dominance = (btc_data['market_cap'] / total_market_cap * 100) if btc_data and total_market_cap > 0 else 0
                    
                    _market_cache['data'] = data
                    _market_cache['timestamp'] = current_time
                    _market_cache['total_market_cap'] = total_market_cap
                    _market_cache['total_volume'] = total_volume
                    _market_cache['btc_dominance'] = btc_dominance
                    _market_cache['market_cap_change'] = 2.5  # Default fallback
                    _market_cache['volume_change'] = 1.2  # Default fallback
                    _market_cache['btc_dominance_change'] = 0.0  # Default fallback
                    return data
            elif response.status_code == 429:
            'total_volume': _market_cache.get('total_volume', 0),
                time.sleep(2 ** attempt)
                continue
            else:
            'btc_dominance': _market_cache.get('btc_dominance', 0),
                
        except requests.exceptions.Timeout:
            last_error = "Request timeout"
        except requests.exceptions.ConnectionError:
            last_error = "Connection error"
        except Exception as e:
            last_error = str(e)
        
        if attempt < max_retries - 1:
            'market_cap_change': _market_cache.get('market_cap_change', 2.5),
    
    print(f"Error fetching market data after {max_retries} attempts: {last_error}")
    
    if _market_cache['data'] is not None:
        return _market_cache['data'][:per_page]
    
    return DEFAULT_COINS[:per_page]



        'volume_change': _market_cache.get('volume_change', 1.2),
        'btc_dominance_change': _market_cache.get('btc_dominance_change', 0.0)
    }


def send_email(to_email, subject, body_html):
    """Send email to user
    
    Returns:
        tuple: (success: bool, error_message: str or None)
    """
    mail_server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
    mail_port = current_app.config.get('MAIL_PORT', 587)
    mail_use_tls = current_app.config.get('MAIL_USE_TLS', True)
    mail_username = current_app.config.get('MAIL_USERNAME', '')
    mail_password = current_app.config.get('MAIL_PASSWORD', '')
    mail_from_email = current_app.config.get('MAIL_FROM_EMAIL', '')
    mail_from_name = current_app.config.get('MAIL_FROM_NAME', 'BitVista')
    
    if not mail_username or not mail_password or not mail_from_email:
        error_msg = "Email not configured. Please check MAIL_USERNAME, MAIL_PASSWORD, and MAIL_FROM_EMAIL settings."
        print(f"Email Error: {error_msg}")
        return False, error_msg
    
    try:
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
        return False, error_msg


def send_deposit_initiated_email(user, amount, wallet_address, network):
    """Send email notification when deposit is initiated
    
    Returns:
        tuple: (success: bool, error_message: str or None)
    """
    subject = 'BitVista - Deposit Initiated'
    body = f"""<html>
<body>
    <h2>Deposit Initiated!</h2>
    <p>Hello,</p>
    <p>Your deposit request of <strong>${amount:.2f} USDT</strong> has been initiated and is pending admin approval.</p>
    <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 15px 0;">
        <p style="margin: 0;"><strong>Deposit Details:</strong></p>
        <p style="margin: 5px 0;">Amount: ${amount:.2f} USDT</p>
        <p style="margin: 5px 0;">Wallet Address: <code>{wallet_address}</code></p>
        <p style="margin: 5px 0;">Network: {network}</p>
    </div>
    <p>Please ensure you have sent the exact amount to the wallet address above. Once the transaction is confirmed on the blockchain, an admin will approve your deposit.</p>
    <p>Thank you for using BitVista!</p>
    <p>Best regards,<br>The BitVista Team</p>
</body>
</html>"""
    
    return send_email(user.email, subject, body)


def send_verification_email(email, verification_code, purpose='verification'):
    """Send verification code via email
    
    Returns:
        tuple: (success: bool, error_message: str or None)
    """
    mail_use_tls = current_app.config.get('MAIL_USE_TLS', True)
    mail_username = current_app.config.get('MAIL_USERNAME', '')
    mail_password = current_app.config.get('MAIL_PASSWORD', '')
    mail_from_email = current_app.config.get('MAIL_FROM_EMAIL', '')
    mail_from_name = current_app.config.get('MAIL_FROM_NAME', 'BitVista')
    
    if not mail_username or not mail_password or not mail_from_email:
        error_msg = "Email not configured. Please check MAIL_USERNAME, MAIL_PASSWORD, and MAIL_FROM_EMAIL settings."
        print(f"Email Error: {error_msg}")
        return False, error_msg
    
    try:
        msg = MIMEMultipart()
        msg['From'] = f"{mail_from_name} <{mail_from_email}>"
        msg['To'] = email
        
        if purpose == 'verification':
            body = f"""<html><body><h2>Welcome to BitVista!</h2><p>Your verification code: {verification_code}</p></body></html>"""
        else:
            body = f"""<html><body><h2>Password Reset</h2><p>Your verification code: {verification_code}</p></body></html>"""
        
        msg.attach(MIMEText(body, 'html'))
        
        mail_server = current_app.config.get('MAIL_SERVER', 'smtp.gmail.com')
        mail_port = current_app.config.get('MAIL_PORT', 587)
        server = smtplib.SMTP(mail_server, mail_port)
        if mail_use_tls:
            server.starttls()
        server.login(mail_username, mail_password)
        server.sendmail(mail_from_email, email, msg.as_string())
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
        return False, error_msg


@main.route('/')
def index():
    
    raw_market_data = fetch_market_data(per_page=10, use_cache=True)
    market_data = safe_market_data(raw_market_data)
    
    portfolio_data = []
    if current_user.is_authenticated:
    @main.route('/market')
    
    return render_template('home.html', market_data=market_data, portfolio_data=portfolio_data)
def market():
    market_data = fetch_market_data(per_page=100, use_cache=True)
    stats = get_market_stats()
    
    return render_template('market.html', 
                          market_data=market_data, 
                          total_market_cap=stats['total_market_cap'], 
                          market_cap_change=stats.get('market_cap_change', 2.5),
                          total_volume=stats['total_volume'],
                          volume_change=stats.get('volume_change', 1.2),
                          btc_dominance=stats['btc_dominance'],
                          btc_dominance_change=stats.get('btc_dominance_change', 0.0))


@main.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    form = ForgotPasswordForm()
    
    if form.request_code.data:
        verification_code = str(random.randint(100000, 999999))
        session['verification_code'] = verification_code
        user = User.query.filter_by(email=form.email.data).first()
        if user:
            email_sent = send_verification_email(user.email, verification_code, purpose='password_reset')
            if email_sent:
                flash('Verification code sent to your email.', 'success')
            else:
                flash('Failed to send verification email.', 'danger')
        else:
            flash('If this email exists, a code will be sent.', 'info')
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and form.verification_code.data == session.get('verification_code'):
            user.password = form.new_password.data
            db.session.commit()
            flash('Password updated successfully.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Invalid email or verification code.', 'danger')
    
    return render_template('forgot_password.html', form=form)


@main.route('/uap', methods=["POST", 'GET'])
def uap():
    return render_template('uap.html')


@main.route('/exchange', methods=['GET', 'POST'])
@login_required
def exchange():
    form = TradeForm()
    market_data = fetch_market_data(per_page=100, use_cache=True)
    
    if market_data:
        form.symbol.choices = [(coin['id'], f"{coin.get('name', 'Unknown')} ({coin.get('symbol', 'UNK').upper()})") for coin in market_data]
    else:
        form.symbol.choices = [('btc', 'Bitcoin (BTC)'), ('eth', 'Ethereum (ETH)')]

    if request.method == 'POST':
        symbol = request.form.get('symbol')
        quantity_str = request.form.get('quantity')
        trade_type = request.form.get('type')
        order_type = request.form.get('order_type', 'market')
        
        if not symbol or not quantity_str or not trade_type:
            flash('Missing required fields', 'danger')
            return redirect(url_for('main.exchange'))
        
        try:
            quantity = float(quantity_str)
        except (ValueError, TypeError):
            flash('Invalid quantity', 'danger')
            return redirect(url_for('main.exchange'))
        
        if quantity <= 0:
            flash('Quantity must be greater than 0', 'danger')
            return redirect(url_for('main.exchange'))
        
        coin_data = next((coin for coin in market_data if coin.get('id') == symbol), None)
        if not coin_data:
            flash('Invalid coin selection', 'danger')
            return redirect(url_for('main.exchange'))
            
        price = coin_data.get('current_price', 0)
        total_cost = price * quantity
        
        wallet = Wallet.query.filter_by(user_id=current_user.id).first()
        if not wallet:
            wallet = Wallet(user_id=current_user.id, balance=0.0)
            db.session.add(wallet)
            db.session.commit()
            
        if trade_type == 'buy':
            if wallet.balance < total_cost:
                flash('Insufficient balance', 'danger')
                return redirect(url_for('main.exchange'))
            wallet.balance -= total_cost
            asset = Asset.query.filter_by(user_id=current_user.id, symbol=symbol).first()
            if asset:
                asset.quantity += quantity
            else:
                asset = Asset(user_id=current_user.id, symbol=symbol, quantity=quantity)
                db.session.add(asset)
        elif trade_type == 'sell':
            asset = Asset.query.filter_by(user_id=current_user.id, symbol=symbol).first()
            if not asset or asset.quantity < quantity:
                flash('Insufficient quantity', 'danger')
                return redirect(url_for('main.exchange'))
            asset.quantity -= quantity
            wallet.balance += total_cost
            if asset.quantity <= 0:
                db.session.delete(asset)
        else:
            flash('Invalid trade type', 'danger')
            return redirect(url_for('main.exchange'))
        
        transaction = Transaction(user_id=current_user.id, symbol=symbol, type=trade_type, quantity=quantity, price=price)
        db.session.add(transaction)
        db.session.commit()
        flash(f'Trade executed: {trade_type.capitalize()} {quantity} {symbol.upper()} at ${price:.2f}', 'success')
        return redirect(url_for('main.exchange'))
        
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    return render_template('exchange.html', form=form, market_data=market_data, transactions=transactions)


@main.route('/option_trading', methods=['POST', 'GET'])
@login_required
def opt():
    form = TradeForm()
    market_data = fetch_market_data(per_page=100, use_cache=True)
    
    if market_data:
        form.symbol.choices = [(coin['id'], f"{coin.get('name', 'Unknown')} ({coin.get('symbol', 'UNK').upper()})") for coin in market_data]
    else:
        form.symbol.choices = [('btc', 'Bitcoin (BTC)'), ('eth', 'Ethereum (ETH)')]

    if request.method == 'POST':
        symbol = request.form.get('symbol')
        quantity_str = request.form.get('quantity')
        trade_type = request.form.get('type')
        
        if not symbol or not quantity_str or not trade_type:
            flash('Missing required fields', 'danger')
            return redirect(url_for('main.opt'))
        
        try:
            quantity = float(quantity_str)
        except (ValueError, TypeError):
            flash('Invalid quantity', 'danger')
            return redirect(url_for('main.opt'))
        
        coin_data = next((coin for coin in market_data if coin.get('id') == symbol), None)
        if not coin_data:
            flash('Invalid coin selection', 'danger')
            return redirect(url_for('main.opt'))
            
        price = coin_data.get('current_price', 0)
        total_cost = price * quantity
        
        wallet = Wallet.query.filter_by(user_id=current_user.id).first()
        if not wallet:
            wallet = Wallet(user_id=current_user.id, balance=0.0)
            db.session.add(wallet)
            db.session.commit()
            
        if trade_type == 'buy':
            if wallet.balance < total_cost:
                flash('Insufficient balance', 'danger')
                return redirect(url_for('main.opt'))
            wallet.balance -= total_cost
            asset = Asset.query.filter_by(user_id=current_user.id, symbol=symbol).first()
            if asset:
                asset.quantity += quantity
            else:
                asset = Asset(user_id=current_user.id, symbol=symbol, quantity=quantity)
                db.session.add(asset)
        elif trade_type == 'sell':
            asset = Asset.query.filter_by(user_id=current_user.id, symbol=symbol).first()
            if not asset or asset.quantity < quantity:
                flash('Insufficient quantity', 'danger')
                return redirect(url_for('main.opt'))
            asset.quantity -= quantity
            wallet.balance += total_cost
            if asset.quantity <= 0:
                db.session.delete(asset)
        
        transaction = Transaction(user_id=current_user.id, symbol=symbol, type=trade_type, quantity=quantity, price=price)
        db.session.add(transaction)
        db.session.commit()
        flash(f'Trade executed: {trade_type.capitalize()} {quantity} {symbol.upper()} at ${price:.2f}', 'success')
        return redirect(url_for('main.opt'))
        
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    return render_template('option_trading.html', form=form, market_data=market_data, transactions=transactions)


@main.route('/transaction')
@login_required
def transaction():
    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    return render_template('transaction.html', transactions=transactions)


@main.route('/assets', methods=['GET', 'POST'])
@login_required
def assets():
    withdraw_form = WithdrawForm()
    deposit_form = DepositForm()
    transfer_form = TransferForm()
    credit_score = current_user.credit_score if current_user.is_authenticated else None
    
    top_coins = fetch_market_data(per_page=10, use_cache=True)
    
    # Get the submit button value to determine which form was submitted
    submit_value = request.form.get('submit', '')
    
    # Process Withdraw form
    if submit_value == 'Withdraw' and withdraw_form.validate():
        amount = withdraw_form.amount.data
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
    if submit_value == 'Transfer' and transfer_form.validate():
        recipient_email = transfer_form.recipient_email.data
        amount = float(transfer_form.amount.data)
        recipient = User.query.filter_by(email=recipient_email).first()
        if recipient:
            wallet = Wallet.query.filter_by(user_id=current_user.id).first()
            if not wallet:
                wallet = Wallet(user_id=current_user.id, balance=0.0, address=DEFAULT_USDT_ADDRESS, network=DEFAULT_NETWORK)
                db.session.add(wallet)
            if wallet.balance >= amount:
                wallet.balance -= amount
                transaction = Transaction(user_id=current_user.id, recipient_id=recipient.id, symbol='USD', type='transfer', quantity=amount, price=0.0, status='pending')
                db.session.add(transaction)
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
                
                flash(f'Transfer to {recipient_email} initiated. Pending admin approval.', 'info')
            else:
                flash('Insufficient balance', 'danger')
        else:
            flash('Recipient not found', 'danger')
        return redirect(url_for('main.assets'))

    market_data = fetch_market_data(per_page=100, use_cache=True)
    user_assets = Asset.query.filter_by(user_id=current_user.id).all()
    if market_data:
        prices = {coin.get('symbol', '').lower().strip(): coin.get('current_price', 0) for coin in market_data}
        for asset in user_assets:
            symbol = asset.symbol.lower().strip()
            quantity = float(asset.quantity) if asset.quantity else 0
            price = prices.get(symbol, 0)
            asset.current_value = price * quantity
    else:
        for asset in user_assets:
            asset.current_value = 0
    
    db.session.commit()

    return render_template('assets.html', assets=user_assets, top_coins=top_coins, withdraw_form=withdraw_form, deposit_form=deposit_form, transfer_form=transfer_form, credit_score=credit_score)


@main.route('/price_alerts', methods=['GET', 'POST'])
@login_required
def price_alerts():
    form = PriceAlertForm()
    
    market_data = fetch_market_data(per_page=100, use_cache=True)
    if market_data:
        form.coin.choices = [(coin['id'], f"{coin.get('name', 'Unknown')} ({coin.get('symbol', 'UNK').upper()})") for coin in market_data]
    else:
        form.coin.choices = [('btc', 'Bitcoin (BTC)'), ('eth', 'Ethereum (ETH)')]

    if form.validate_on_submit():
        coin_id = form.coin.data
        condition = form.condition.data
        target_price = float(form.target_price.data)
        
        coin_data = next((coin for coin in market_data if coin.get('id') == coin_id), None)
        symbol = coin_data.get('symbol', coin_id) if coin_data else coin_id
        
        alert = PriceAlert(
            user_id=current_user.id,
            coin_id=coin_id,
            symbol=symbol.upper(),
            target_price=target_price,
            condition=condition
        )
        db.session.add(alert)
        db.session.commit()
        flash('Price alert created successfully!', 'success')
        return redirect(url_for('main.price_alerts'))

    alerts = PriceAlert.query.filter_by(user_id=current_user.id).order_by(PriceAlert.created_at.desc()).all()
    
    return render_template('price_alerts.html', form=form, alerts=alerts)


@main.route('/delete_alert/<int:alert_id>', methods=['GET', 'POST'])
@login_required
def delete_alert(alert_id):
    alert = PriceAlert.query.get_or_404(alert_id)
    if alert.user_id != current_user.id:
        flash('You do not have permission to delete this alert', 'danger')
        return redirect(url_for('main.price_alerts'))
    
    db.session.delete(alert)
    db.session.commit()
    flash('Alert deleted successfully', 'success')
    return redirect(url_for('main.price_alerts'))


@main.route('/security', methods=['GET', 'POST'])
@login_required
def security():
    two_factor_form = TwoFactorSetupForm()
    api_key_form = APIKeyForm()
    
    provisioning_uri = None
    
    if request.method == 'POST':
        if 'submit' in request.form and two_factor_form.validate():
            secret = pyotp.random_base32()
            current_user.two_factor_secret = secret
            db.session.commit()
            provisioning_uri = pyotp.totp.TOTP(secret).provisioning_uri(
                name=current_user.email,
                issuer_name='BitVista'
            )
            two_factor_form.secret.data = secret
            return render_template('security.html', 
                                  two_factor_form=two_factor_form,
                                  api_key_form=api_key_form,
                                  two_factor_enabled=current_user.two_factor_enabled,
                                  provisioning_uri=provisioning_uri,
                                  api_enabled=current_user.api_enabled,
                                  api_key=current_user.api_key)
    
    if api_key_form.validate_on_submit():
        if 'submit' in request.form:
            api_key, api_secret = current_user.generate_api_key()
            db.session.commit()
            flash('API key generated successfully!', 'success')
        elif 'revoke' in request.form:
            current_user.api_enabled = False
            current_user.api_key = None
            current_user.api_secret = None
            db.session.commit()
            flash('API key revoked.', 'info')
    
    provisioning_uri = None
    if current_user.two_factor_enabled and current_user.two_factor_secret:
        provisioning_uri = pyotp.totp.TOTP(current_user.two_factor_secret).provisioning_uri(
            name=current_user.email,
            issuer_name='BitVista'
        )
    
    return render_template('security.html', 
                          two_factor_form=two_factor_form,
                          api_key_form=api_key_form,
                          two_factor_enabled=current_user.two_factor_enabled,
                          provisioning_uri=provisioning_uri,
                          api_enabled=current_user.api_enabled,
                          api_key=current_user.api_key)


@main.route('/enable_2fa', methods=['POST'])
@login_required
def enable_2fa():
    form = TwoFactorSetupForm()
    if form.validate_on_submit():
        secret = current_user.two_factor_secret
        totp = pyotp.TOTP(secret)
        if totp.verify(form.code.data):
            current_user.two_factor_enabled = True
            db.session.commit()
            flash('2FA enabled successfully!', 'success')
        else:
            flash('Invalid verification code.', 'danger')
    return redirect(url_for('main.security'))


@main.route('/disable_2fa', methods=['POST'])
@login_required
def disable_2fa():
    form = TwoFactorVerifyForm()
    if form.validate_on_submit():
        secret = current_user.two_factor_secret
        totp = pyotp.TOTP(secret)
        if totp.verify(form.code.data):
            current_user.two_factor_enabled = False
            current_user.two_factor_secret = None
            db.session.commit()
            flash('2FA disabled successfully!', 'success')
        else:
            flash('Invalid verification code.', 'danger')
    return redirect(url_for('main.security'))


@main.route('/kyc', methods=['GET', 'POST'])
@login_required
def kyc():
    form = KYCSubmitForm()
    kyc_status = current_user.kyc_status if current_user.is_authenticated else 'pending'
    
    if form.validate_on_submit():
        current_user.kyc_full_name = form.full_name.data
        current_user.kyc_date_of_birth = form.date_of_birth.data
        current_user.kyc_nationality = form.nationality.data
        current_user.kyc_id_type = form.id_type.data
        current_user.kyc_id_number = form.id_number.data
        current_user.kyc_address = form.address.data
        current_user.kyc_city = form.city.data
        current_user.kyc_country = form.country.data
        current_user.kyc_status = 'submitted'
        db.session.commit()
        flash('KYC application submitted successfully!', 'success')
        return redirect(url_for('main.kyc'))
    
    return render_template('kyc.html', form=form, kyc_status=kyc_status)


@main.route('/fiat_gateway', methods=['GET', 'POST'])
@login_required
def fiat_gateway():
    deposit_form = FiatDepositForm()
    withdraw_form = FiatWithdrawForm()
    
    fiat_balance = current_user.fiat_balance if current_user.is_authenticated else 0.0
    
    transactions = Transaction.query.filter(
        Transaction.user_id == current_user.id,
        Transaction.symbol == 'USD',
        Transaction.type.in_(['fiat_deposit', 'fiat_withdraw'])
    ).order_by(Transaction.timestamp.desc()).all()
    
    if deposit_form.validate_on_submit():
        amount = float(deposit_form.amount.data)
        current_user.fiat_balance += amount
        current_user.bank_name = deposit_form.bank_name.data
        current_user.bank_account_name = deposit_form.account_name.data
        current_user.bank_account_number = deposit_form.account_number.data
        
        transaction = Transaction(
            user_id=current_user.id,
            symbol='USD',
            type='fiat_deposit',
            quantity=amount,
            price=0.0,
            status='pending'
        )
        db.session.add(transaction)
        db.session.commit()
        flash('Fiat deposit request submitted!', 'success')
        return redirect(url_for('main.fiat_gateway'))
    
    if withdraw_form.validate_on_submit():
        amount = float(withdraw_form.amount.data)
        if current_user.fiat_balance >= amount:
            current_user.fiat_balance -= amount
            current_user.bank_name = withdraw_form.bank_name.data
            current_user.bank_account_name = withdraw_form.account_name.data
            current_user.bank_account_number = withdraw_form.account_number.data
            
            transaction = Transaction(
                user_id=current_user.id,
                symbol='USD',
                type='fiat_withdraw',
                quantity=amount,
                price=0.0,
                status='pending'
            )
            db.session.add(transaction)
            db.session.commit()
            flash('Fiat withdrawal request submitted!', 'success')
        else:
            flash('Insufficient fiat balance', 'danger')
        return redirect(url_for('main.fiat_gateway'))
    
    return render_template('fiat_gateway.html', 
                          deposit_form=deposit_form, 
                          withdraw_form=withdraw_form,
                          fiat_balance=fiat_balance,
                          transactions=transactions)


@auth.route('/verify_signup', methods=['GET', 'POST'])
def verify_signup():
    if request.method == 'POST':
        code = request.form.get('verification_code')
        
        if code == session.get('signup_verification_code'):
            email = session.get('signup_email')
            password = session.get('signup_password')
            
            if email and password:
                if User.query.filter_by(email=email).first():
                    flash('Email already exists. Please register again.', 'danger')
                    return redirect(url_for('auth.register'))
                
                user = User(email=email, password=password, is_verified=True)
                db.session.add(user)
                db.session.commit()
                
                wallet = Wallet(user_id=user.id, balance=0.0, address=DEFAULT_USDT_ADDRESS, network='TRC-20')
                db.session.add(wallet)
                db.session.commit()
                
                session.pop('signup_verification_code', None)
                session.pop('signup_email', None)
                session.pop('signup_password', None)
                
                flash('Account verified! Please login.', 'success')
                return redirect(url_for('auth.login'))
        else:
            flash('Invalid verification code.', 'danger')
    
    return render_template('verify_signup.html')


@auth.route('/resend_verification')
def resend_verification():
    email = session.get('signup_email')
    if email:
        verification_code = str(random.randint(100000, 999999))
        session['signup_verification_code'] = verification_code
        email_sent = send_verification_email(email, verification_code, purpose='verification')
        if email_sent:
            flash('Verification code sent to your email.', 'success')
        else:
            flash('Failed to send verification email. Please try again or contact support.', 'danger')
    else:
        flash('No email found in session. Please register again.', 'danger')
        return redirect(url_for('auth.register'))
    return redirect(url_for('auth.verify_signup'))


@auth.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already exists.', 'danger')
            return redirect(url_for('auth.register'))

        verification_code = str(random.randint(100000, 999999))
        session['signup_email'] = form.email.data
        session['signup_verification_code'] = verification_code
        session['signup_password'] = form.password.data
        
        email_sent = send_verification_email(form.email.data, verification_code, purpose='verification')
        if email_sent:
            flash('Verification code sent to your email.', 'success')
        else:
            flash('Failed to send verification email. Please try again.', 'danger')
        
        return redirect(url_for('auth.verify_signup'))
    return render_template('register.html', form=form)



@auth.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.password == form.password.data:
            # Admin users bypass email verification
            if not user.is_admin and not user.is_verified:
                flash('Please verify your email first.', 'warning')
                session['signup_email'] = user.email
                return redirect(url_for('auth.verify_signup'))
            
            # Login user directly - no 2FA required
            login_user(user)
            
            if not user.wallet:
                wallet = Wallet(
                    user_id=user.id,
                    balance=0.0,
                    address=DEFAULT_USDT_ADDRESS,
                    network=DEFAULT_NETWORK
                )
                db.session.add(wallet)
                db.session.commit()
            
            return redirect(url_for('main.index'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html', form=form)


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))


@admin.route('/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('You do not have permission', 'danger')
        return redirect(url_for('main.index'))
    
    users = User.query.filter_by(is_admin=False).all()
    
    total_balance = 0
    for user in users:
        if user.wallet:
            total_balance += user.wallet.balance or 0
    
    return render_template('admin_dashboard.html', users=users, total_balance=total_balance)


@admin.route('/delete_user/<int:user_id>', methods=['POST', 'GET'])
def delete_user(user_id):
    if not current_user.is_admin:
        flash("No permission", 'danger')
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("User deleted")
    return redirect(url_for('admin.admin_dashboard'))


@admin.route('/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    if not current_user.is_admin:
        flash('No permission', 'danger')
        return redirect(url_for('main.index'))
    
    user = User.query.get_or_404(user_id)
    form = AdminEditForm(obj=user)
    
    if form.validate_on_submit():
        form.populate_obj(user)
        
        wallet = Wallet.query.filter_by(user_id=user.id).first()
        if not wallet:
            wallet = Wallet(user_id=user.id, balance=0.0)
            db.session.add(wallet)
        
        if form.balance.data is not None:
            wallet.balance = form.balance.data
        
        wallet = Wallet.query.filter_by(user_id=user.id).first()
        if not wallet:
            wallet = Wallet(user_id=user.id, balance=0.0, address=form.wallet_address.data)
            db.session.add(wallet)
        else:
            wallet.address = form.wallet_address.data
        
        user.is_frozen = form.is_frozen.data
        
        if form.new_password.data:
            user.password = form.new_password.data

        db.session.commit()
        flash('User updated', 'success')
        return redirect(url_for('admin.admin_dashboard'))
    
    wallet = Wallet.query.filter_by(user_id=user.id).first()
    if wallet:
        form.balance.data = wallet.balance
    
    return render_template('admin_edit.html', form=form, user=user)


@admin.route('/transactions/<int:user_id>', methods=['GET'])
@login_required
def user_transactions(user_id):
    user = User.query.get_or_404(user_id)
    transactions = Transaction.query.filter_by(user_id=user.id).all()
    return render_template('transaction.html', user=user, transactions=transactions)


@admin.route('/approve_transaction/<int:transaction_id>', methods=['POST','GET'])
@login_required
def approve_transaction(transaction_id):
    if not current_user.is_admin:
        flash('No permission', 'danger')
        return redirect(url_for('main.index'))
    
    transaction = Transaction.query.get_or_404(transaction_id)
    
    # Only process deposit, withdraw, and transfer transactions
    # Buy/Sell transactions are automatically completed without admin approval
    if transaction.type in ['deposit', 'withdraw', 'transfer']:
        transaction.status = 'approved'
        
        # Get user's wallet
        wallet = Wallet.query.filter_by(user_id=transaction.user_id).first()
        if wallet:
            if transaction.type == 'deposit':
                # Add balance for deposit
                wallet.balance = (wallet.balance or 0) + transaction.quantity
            elif transaction.type == 'withdraw':
                # Balance was already reserved when user initiated withdrawal
                pass  # No additional action needed
            elif transaction.type == 'transfer':
                # Handle transfer to recipient
                recipient_email = request.form.get('recipient_email') if request.method == 'POST' else None
                if transaction.recipient_id:
                    recipient_wallet = Wallet.query.filter_by(user_id=transaction.recipient_id).first()
                    if recipient_wallet:
                        recipient_wallet.balance = (recipient_wallet.balance or 0) + transaction.quantity
        
        db.session.commit()
        flash('Transaction approved.', 'success')
    elif transaction.type in ['buy', 'sell']:
        # Buy/sell transactions are auto-approved, just mark as completed
        transaction.status = 'completed'
        db.session.commit()
        flash('Trade transaction already processed.', 'info')
    
    return redirect(url_for('admin.admin_dashboard'))


@admin.route('/reject_transaction/<int:transaction_id>', methods=['POST','GET'])
@login_required
def reject_transaction(transaction_id):
    if not current_user.is_admin:
        flash('No permission', 'danger')
        return redirect(url_for('main.index'))
    
    transaction = Transaction.query.get_or_404(transaction_id)
    
    # Only reject deposit, withdraw, and transfer transactions
    # Buy/Sell cannot be rejected as they are instant
    if transaction.type in ['deposit', 'withdraw', 'transfer']:
        transaction.status = 'rejected'
        
        # If rejecting a withdrawal or transfer, refund the user's balance
        if transaction.type == 'withdraw':
            wallet = Wallet.query.filter_by(user_id=transaction.user_id).first()
            if wallet:
                wallet.balance = (wallet.balance or 0) + transaction.quantity
        
        # For transfer, we would need recipient tracking - just mark as rejected
        db.session.commit()
        flash('Transaction rejected.', 'danger')
    else:
        flash('Cannot reject buy/sell transactions.', 'warning')
    
    return redirect(url_for('admin.admin_dashboard'))
