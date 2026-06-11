from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, DecimalField, SubmitField, BooleanField, EmailField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, Optional

class ForgotPasswordForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    new_password = PasswordField('New Password')
    verification_code = StringField('Verification Code')
    submit = SubmitField('Submit')
    request_code = SubmitField('Get Verification Code')


class RegistrationForm(FlaskForm):
    email = StringField('Please Enter Your Email Address', validators=[DataRequired(), Email()])
    password = PasswordField('Please Enter your Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Please Confirm your Password', validators=[DataRequired(), EqualTo('password')])
    is_admin = BooleanField('Create as Admin Account')
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Account', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class TradeForm(FlaskForm):
    symbol = SelectField('Coin', choices=[], validators=[DataRequired()])
    coin = SelectField('Coin', choices=[], validators=[DataRequired()])
    order_type = SelectField('Order Type', choices=[
        ('market', 'Market Order'),
        ('limit', 'Limit Order'),
        ('stop_loss', 'Stop-Loss')
    ], default='market')
    pair = SelectField('Pair', choices=[
        ('USDT', 'USDT'),
        ('BTC', 'BTC'),
        ('ETH', 'ETH')
    ], default='USDT')
    type = SelectField('Side', choices=[('buy', 'Buy'), ('sell', 'Sell')], validators=[DataRequired()])
    quantity = DecimalField('Quantity', places=8, validators=[DataRequired(), NumberRange(min=0.00000001)])
    price = DecimalField('Price (for Limit/Stop)', places=8, validators=[Optional()])
    stop_price = DecimalField('Stop Price', places=8, validators=[Optional()])
    submit = SubmitField('Execute Trade')

class AdminEditForm(FlaskForm):
    wallet_address = StringField('Wallet Address', validators=[DataRequired()])
    is_frozen = BooleanField('Freeze Account')
    credit_score = IntegerField('Credit Score')
    email = StringField('Email', validators=[DataRequired(), Email()])
    balance = DecimalField('Wallet Balance', places=2, validators=[NumberRange(min=0)])
    new_password = PasswordField('New Password')
    submit = SubmitField('Update User')


class WithdrawForm(FlaskForm):
    amount = DecimalField('Amount', places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    network = SelectField('Network', choices=[
        ('TRC-20', 'TRC-20 (TRON)'),
        ('ERC-20', 'ERC-20 (Ethereum)'),
        ('BEP-20', 'BEP-20 (BNB Smart Chain)')
    ], default='TRC-20')
    submit = SubmitField('Withdraw')


class DepositForm(FlaskForm):
    amount = DecimalField('Amount', places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    submit = SubmitField('Deposit')


class TransferForm(FlaskForm):
    recipient_email = StringField('Wallet Address or Email', validators=[DataRequired()])
    amount = DecimalField('Amount', places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    submit = SubmitField('Transfer')


# New forms for Phase 1 & 2 features

class TwoFactorSetupForm(FlaskForm):
    """Form for setting up 2FA"""
    secret = StringField('Secret Key', validators=[DataRequired()])
    code = StringField('Verification Code', validators=[DataRequired(), Length(min=6, max=6)])
    submit = SubmitField('Enable 2FA')


class TwoFactorVerifyForm(FlaskForm):
    """Form for verifying 2FA during login"""
    code = StringField('2FA Code', validators=[DataRequired(), Length(min=6, max=6)])
    submit = SubmitField('Verify')


class KYCSubmitForm(FlaskForm):
    """Form for KYC identity verification"""
    full_name = StringField('Full Name (as per ID)', validators=[DataRequired()])
    date_of_birth = StringField('Date of Birth', validators=[DataRequired()])
    nationality = SelectField('Nationality', choices=[
        ('', 'Select Country'),
        ('US', 'United States'),
        ('UK', 'United Kingdom'),
        ('CA', 'Canada'),
        ('AU', 'Australia'),
        ('DE', 'Germany'),
        ('FR', 'France'),
        ('JP', 'Japan'),
        ('SG', 'Singapore'),
        ('IN', 'India'),
        ('OTHER', 'Other')
    ], validators=[DataRequired()])
    id_type = SelectField('ID Type', choices=[
        ('passport', 'Passport'),
        ('driver_license', "Driver's License"),
        ('national_id', 'National ID Card')
    ], validators=[DataRequired()])
    id_number = StringField('ID Number', validators=[DataRequired()])
    address = StringField('Street Address', validators=[DataRequired()])
    city = StringField('City', validators=[DataRequired()])
    country = SelectField('Country', choices=[
        ('', 'Select Country'),
        ('US', 'United States'),
        ('UK', 'United Kingdom'),
        ('CA', 'Canada'),
        ('AU', 'Australia'),
        ('DE', 'Germany'),
        ('FR', 'France'),
        ('JP', 'Japan'),
        ('SG', 'Singapore'),
        ('IN', 'India'),
        ('OTHER', 'Other')
    ], validators=[DataRequired()])
    submit = SubmitField('Submit KYC')


class FiatDepositForm(FlaskForm):
    """Form for fiat deposits via bank"""
    amount = DecimalField('Amount (USD)', places=2, validators=[DataRequired(), NumberRange(min=10)])
    bank_name = StringField('Bank Name', validators=[DataRequired()])
    account_name = StringField('Account Holder Name', validators=[DataRequired()])
    account_number = StringField('Account Number', validators=[DataRequired()])
    swift_code = StringField('SWIFT/BIC Code', validators=[DataRequired()])
    submit = SubmitField('Submit Deposit Request')


class FiatWithdrawForm(FlaskForm):
    """Form for fiat withdrawals to bank"""
    amount = DecimalField('Amount (USD)', places=2, validators=[DataRequired(), NumberRange(min=10)])
    bank_name = StringField('Bank Name', validators=[DataRequired()])
    account_name = StringField('Account Holder Name', validators=[DataRequired()])
    account_number = StringField('Account Number', validators=[DataRequired()])
    swift_code = StringField('SWIFT/BIC Code', validators=[DataRequired()])
    submit = SubmitField('Submit Withdrawal Request')


class PriceAlertForm(FlaskForm):
    """Form for creating price alerts"""
    coin = SelectField('Coin', choices=[], validators=[DataRequired()])
    condition = SelectField('Condition', choices=[
        ('above', 'Price Above'),
        ('below', 'Price Below')
    ], validators=[DataRequired()])
    target_price = DecimalField('Target Price ($)', places=2, validators=[DataRequired(), NumberRange(min=0.01)])
    submit = SubmitField('Create Alert')


class APIKeyForm(FlaskForm):
    """Form for managing API keys"""
    submit = SubmitField('Generate New API Key')
    revoke = SubmitField('Revoke API Key')


class OrderForm(FlaskForm):
    """Form for advanced order entry"""
    symbol = SelectField('Coin', choices=[], validators=[DataRequired()])
    coin = SelectField('Coin', choices=[], validators=[DataRequired()])
    pair = SelectField('Trading Pair', choices=[
        ('USDT', 'USDT'),
        ('BTC', 'BTC'),
        ('ETH', 'ETH'),
        ('BNB', 'BNB')
    ], default='USDT')
    side = SelectField('Side', choices=[('buy', 'Buy'), ('sell', 'Sell')], validators=[DataRequired()])
    order_type = SelectField('Order Type', choices=[
        ('market', 'Market'),
        ('limit', 'Limit'),
        ('stop_loss', 'Stop Loss'),
        ('stop_limit', 'Stop Limit')
    ], default='market')
    quantity = DecimalField('Quantity', places=8, validators=[DataRequired(), NumberRange(min=0.00000001)])
    price = DecimalField('Price', places=8, validators=[Optional()])
    stop_price = DecimalField('Stop Price', places=8, validators=[Optional()])
    time_in_force = SelectField('Time in Force', choices=[
        ('GTC', 'Good Till Cancel'),
        ('IOC', 'Immediate or Cancel'),
        ('FOK', 'Fill or Kill')
    ], default='GTC')
    submit = SubmitField('Place Order')
