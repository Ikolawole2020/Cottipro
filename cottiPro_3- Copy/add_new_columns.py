"""
Migration script to add new columns to the User, Transaction, Asset, and Order tables.
Run this script to update your existing database with the new fields.
"""
from app import create_app
from extensions import db
from models import User, Transaction, Asset, Order, PriceAlert

def migrate_database():
    app = create_app()
    with app.app_context():
        # Add new columns to User table
        print("Adding new columns to User table...")
        
        # Check if columns exist and add if they don't
        try:
            # User table new columns
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN two_factor_enabled BOOLEAN DEFAULT 0"))
            print("  - Added two_factor_enabled")
        except:
            print("  - two_factor_enabled already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN two_factor_secret VARCHAR(32)"))
            print("  - Added two_factor_secret")
        except:
            print("  - two_factor_secret already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_status VARCHAR(20) DEFAULT 'pending'"))
            print("  - Added kyc_status")
        except:
            print("  - kyc_status already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_full_name VARCHAR(100)"))
            print("  - Added kyc_full_name")
        except:
            print("  - kyc_full_name already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_date_of_birth DATE"))
            print("  - Added kyc_date_of_birth")
        except:
            print("  - kyc_date_of_birth already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_nationality VARCHAR(50)"))
            print("  - Added kyc_nationality")
        except:
            print("  - kyc_nationality already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_id_number VARCHAR(50)"))
            print("  - Added kyc_id_number")
        except:
            print("  - kyc_id_number already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_id_type VARCHAR(20)"))
            print("  - Added kyc_id_type")
        except:
            print("  - kyc_id_type already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_address VARCHAR(255)"))
            print("  - Added kyc_address")
        except:
            print("  - kyc_address already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_city VARCHAR(100)"))
            print("  - Added kyc_city")
        except:
            print("  - kyc_city already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_country VARCHAR(50)"))
            print("  - Added kyc_country")
        except:
            print("  - kyc_country already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN kyc_verified_at DATETIME"))
            print("  - Added kyc_verified_at")
        except:
            print("  - kyc_verified_at already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN fiat_balance FLOAT DEFAULT 0.0"))
            print("  - Added fiat_balance")
        except:
            print("  - fiat_balance already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN bank_account_name VARCHAR(100)"))
            print("  - Added bank_account_name")
        except:
            print("  - bank_account_name already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN bank_account_number VARCHAR(50)"))
            print("  - Added bank_account_number")
        except:
            print("  - bank_account_number already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN bank_name VARCHAR(100)"))
            print("  - Added bank_name")
        except:
            print("  - bank_name already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN bank_country VARCHAR(50)"))
            print("  - Added bank_country")
        except:
            print("  - bank_country already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN last_login DATETIME"))
            print("  - Added last_login")
        except:
            print("  - last_login already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN last_login_ip VARCHAR(45)"))
            print("  - Added last_login_ip")
        except:
            print("  - last_login_ip already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN login_history TEXT"))
            print("  - Added login_history")
        except:
            print("  - login_history already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN api_enabled BOOLEAN DEFAULT 0"))
            print("  - Added api_enabled")
        except:
            print("  - api_enabled already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN api_key VARCHAR(64)"))
            print("  - Added api_key")
        except:
            print("  - api_key already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN api_secret VARCHAR(64)"))
            print("  - Added api_secret")
        except:
            print("  - api_secret already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE user ADD COLUMN api_rate_limit INTEGER DEFAULT 60"))
            print("  - Added api_rate_limit")
        except:
            print("  - api_rate_limit already exists or error")
        
        # Add new columns to Transaction table
        print("\nAdding new columns to Transaction table...")
        
        try:
            db.session.execute(db.text("ALTER TABLE transaction ADD COLUMN order_type VARCHAR(20) DEFAULT 'market'"))
            print("  - Added order_type")
        except:
            print("  - order_type already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE transaction ADD COLUMN pair VARCHAR(20) DEFAULT 'USDT'"))
            print("  - Added pair")
        except:
            print("  - pair already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE transaction ADD COLUMN stop_price FLOAT"))
            print("  - Added stop_price")
        except:
            print("  - stop_price already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE transaction ADD COLUMN limit_price FLOAT"))
            print("  - Added limit_price")
        except:
            print("  - limit_price already exists or error")
        
        # Add new columns to Asset table
        print("\nAdding new columns to Asset table...")
        
        try:
            db.session.execute(db.text("ALTER TABLE asset ADD COLUMN average_buy_price FLOAT DEFAULT 0.0"))
            print("  - Added average_buy_price")
        except:
            print("  - average_buy_price already exists or error")
            
        try:
            db.session.execute(db.text("ALTER TABLE asset ADD COLUMN current_value FLOAT DEFAULT 0.0"))
            print("  - Added current_value")
        except:
            print("  - current_value already exists or error")
        
        # Add new columns to Wallet table
        print("\nAdding new columns to Wallet table...")
        
        try:
            db.session.execute(db.text("ALTER TABLE wallet ADD COLUMN network VARCHAR(20) DEFAULT 'TRC-20'"))
            print("  - Added network")
        except:
            print("  - network already exists or error")
        
        db.session.commit()
        
        # Create new tables
        print("\nCreating new tables...")
        
        try:
            PriceAlert.__table__.create(db.engine)
            print("  - Created price_alert table")
        except:
            print("  - price_alert table already exists")
            
        try:
            Order.__table__.create(db.engine)
            print("  - Created order table")
        except:
            print("  - order table already exists")
        
        print("\n✅ Database migration completed successfully!")
        print("You can now run the application.")

if __name__ == "__main__":
    migrate_database()
