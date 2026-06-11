"""
Script to update existing users' wallet addresses with the default USDT deposit address.
Run this script to migrate existing users to use the default wallet address.
"""
from app import app
from extensions import db
from models import Wallet

# Default USDT wallet address
DEFAULT_USDT_ADDRESS = '0xdAa592adeb17d3eD62C4607C2f5bCC6B6133EC84'
DEFAULT_NETWORK = 'TRC-20'

def update_existing_wallets():
    with app.app_context():
        # Find all wallets without an address
        wallets_without_address = Wallet.query.filter(
            (Wallet.address == None) | (Wallet.address == '')
        ).all()
        
        print(f"Found {len(wallets_without_address)} wallets without addresses")
        
        for wallet in wallets_without_address:
            wallet.address = DEFAULT_USDT_ADDRESS
            wallet.network = DEFAULT_NETWORK
            print(f"Updated wallet for user_id {wallet.user_id}: {wallet.address}")
        
        db.session.commit()
        print("Update complete!")

if __name__ == '__main__':
    update_existing_wallets()
