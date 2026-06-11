"""
Fix script to add missing columns to the Transaction table.
"""
from app import create_app
from extensions import db

def fix_transaction_table():
    app = create_app()
    with app.app_context():
        # Add missing columns to Transaction table (quoted because transaction is reserved)
        columns = [
            ("order_type", "VARCHAR(20) DEFAULT 'market'"),
            ("pair", "VARCHAR(20) DEFAULT 'USDT'"),
            ("stop_price", "FLOAT"),
            ("limit_price", "FLOAT")
        ]
        
        for col_name, col_type in columns:
            try:
                db.session.execute(db.text(f'ALTER TABLE "transaction" ADD COLUMN {col_name} {col_type}'))
                print(f"Added column: {col_name}")
            except Exception as e:
                print(f"Column {col_name}: {e}")
        
        db.session.commit()
        print("\n✅ Transaction table fixed!")

if __name__ == "__main__":
    fix_transaction_table()
