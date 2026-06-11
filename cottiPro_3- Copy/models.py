from extensions import db
from flask_login import UserMixin
from datetime import datetime
import secrets


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # For transfers
    symbol = db.Column(db.String(10), nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'withdraw', 'deposit', 'transfer', 'buy', 'sell'
    quantity = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(10), default='pending')  # 'pending', 'approved', 'rejected', 'completed'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    order_type = db.Column(db.String(20), default='market')  # 'market', 'limit', 'stop_loss'
    pair = db.Column(db.String(20), default='USDT')  # Trading pair base currency
    stop_price = db.Column(db.Float, nullable=True)  # For stop-loss orders
    limit_price = db.Column(db.Float, nullable=True)  # For limit orders
    
    def __repr__(self):
        return f'<Transaction {self.id} - {self.type} {self.quantity} {self.symbol} - Status: {self.status}>'


class User(UserMixin, db.Model):
    is_frozen = db.Column(db.Boolean, default=False)
    credit_score = db.Column(db.Integer, default=100)
    
    # 2FA fields
    two_factor_enabled = db.Column(db.Boolean, default=False)
    two_factor_secret = db.Column(db.String(32), nullable=True)
    
    # KYC fields
    kyc_status = db.Column(db.String(20), default='pending')  # 'pending', 'submitted', 'approved', 'rejected'
    kyc_full_name = db.Column(db.String(100), nullable=True)
    kyc_date_of_birth = db.Column(db.Date, nullable=True)
    kyc_nationality = db.Column(db.String(50), nullable=True)
    kyc_id_number = db.Column(db.String(50), nullable=True)
    kyc_id_type = db.Column(db.String(20), nullable=True)  # 'passport', 'driver_license', 'national_id'
    kyc_address = db.Column(db.String(255), nullable=True)
    kyc_city = db.Column(db.String(100), nullable=True)
    kyc_country = db.Column(db.String(50), nullable=True)
    kyc_verified_at = db.Column(db.DateTime, nullable=True)
    
    # Fiat gateway
    fiat_balance = db.Column(db.Float, default=0.0)
    bank_account_name = db.Column(db.String(100), nullable=True)
    bank_account_number = db.Column(db.String(50), nullable=True)
    bank_name = db.Column(db.String(100), nullable=True)
    bank_country = db.Column(db.String(50), nullable=True)
    
    # Login tracking
    last_login = db.Column(db.DateTime, nullable=True)
    last_login_ip = db.Column(db.String(45), nullable=True)
    login_history = db.Column(db.Text, nullable=True)  # JSON storing login history
    
    # API access
    api_enabled = db.Column(db.Boolean, default=False)
    api_key = db.Column(db.String(64), unique=True, nullable=True)
    api_secret = db.Column(db.String(64), unique=True, nullable=True)
    api_rate_limit = db.Column(db.Integer, default=60)  # requests per minute
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_verified = db.Column(db.Boolean, default=False)
    wallet = db.relationship('Wallet', backref='user', uselist=False, cascade='all, delete-orphan')
    assets = db.relationship('Asset', backref='user', cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', foreign_keys='Transaction.user_id', backref='user', cascade='all, delete-orphan')
    price_alerts = db.relationship('PriceAlert', backref='user', lazy=True, cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='user', cascade='all, delete-orphan')
    
    def generate_api_key(self):
        """Generate API key and secret for user"""
        self.api_key = secrets.token_hex(32)
        self.api_secret = secrets.token_hex(32)
        self.api_enabled = True
        return self.api_key, self.api_secret
    
    def __repr__(self):
        return f'<User {self.email}>'


class Wallet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    balance = db.Column(db.Float, default=0.0)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    address = db.Column(db.String(255), nullable=True)  # Can be null, or shared among users
    network = db.Column(db.String(20), default='TRC-20')  # TRC-20, ERC-20, etc.


class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    average_buy_price = db.Column(db.Float, default=0.0)  # For P&L calculation
    current_value = db.Column(db.Float, default=0.0)  # Calculated field
    
    def __repr__(self):
        return f'<Asset {self.symbol}: {self.quantity}>'


class PriceAlert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    coin_id = db.Column(db.String(50), nullable=False)  # CoinGecko coin id
    symbol = db.Column(db.String(10), nullable=False)
    target_price = db.Column(db.Float, nullable=False)
    condition = db.Column(db.String(10), nullable=False)  # 'above' or 'below'
    is_active = db.Column(db.Boolean, default=True)
    is_triggered = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    triggered_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<PriceAlert {self.symbol} {self.condition} ${self.target_price}>'


class Order(db.Model):
    """Order book entries for tracking open orders"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    coin_id = db.Column(db.String(50), nullable=False)
    symbol = db.Column(db.String(10), nullable=False)
    pair = db.Column(db.String(10), default='USDT')
    order_type = db.Column(db.String(20), nullable=False)  # 'market', 'limit', 'stop_loss', 'stop_limit'
    side = db.Column(db.String(10), nullable=False)  # 'buy' or 'sell'
    quantity = db.Column(db.Float, nullable=False)
    price = db.Column(db.Float, nullable=True)  # For limit orders
    stop_price = db.Column(db.Float, nullable=True)  # For stop-loss orders
    status = db.Column(db.String(20), default='pending')  # 'pending', 'filled', 'cancelled', 'expired'
    filled_quantity = db.Column(db.Float, default=0.0)
    filled_price = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=True)  # For time-in-force options
    
    def __repr__(self):
        return f'<Order {self.id} {self.side} {self.quantity} {self.symbol} @ {self.price or "market"}>'
