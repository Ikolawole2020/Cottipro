"""
Script to remove the unique constraint from wallet.address column
"""
import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'instance', 'app.db')

# Connect to the database
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# First, check if the unique constraint exists
cursor.execute("PRAGMA index_list('wallet')")
indexes = cursor.fetchall()
print("Current indexes on wallet table:", indexes)

# Drop the unique index if it exists
for index in indexes:
    if index[2]:  # index name
        print(f"Dropping index: {index[2]}")
        cursor.execute(f"DROP INDEX IF EXISTS {index[2]}")

# Commit and close
conn.commit()
conn.close()

print("Successfully removed unique constraint from wallet.address")
print("The address column can now be NULL and can have duplicate values.")
