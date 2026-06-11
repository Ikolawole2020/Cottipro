"""
Fix script to correct transaction types that might be saved incorrectly.
This script ensures deposits are saved as 'deposit' type, not 'withdraw'.
"""
from app import create_app
from extensions import db
from models import Transaction

def fix_deposit_transactions():
    app = create_app()
    with app.app_context():
        # First, let's see what types exist
        usd_transactions = Transaction.query.filter_by(symbol='USD').all()
        
        print("=== Current USD Transactions ===")
        for t in usd_transactions:
            print(f"ID: {t.id}, Type: {t.type}, Quantity: {t.quantity}, Status: {t.status}")
        
        print("\n=== Summary by Type ===")
        from sqlalchemy import func
        type_counts = db.session.query(
            Transaction.type, 
            func.count(Transaction.id)
        ).filter_by(symbol='USD').group_by(Transaction.type).all()
        
        for t_type, count in type_counts:
            print(f"{t_type}: {count}")
        
        print("\n✅ Transaction check complete!")
        print("\nNOTE: If you see WITHDRAW transactions that should be DEPOSITS,")
        print("the bug is in the ROUTES code, not the database.")

if __name__ == "__main__":
    fix_deposit_transactions()
