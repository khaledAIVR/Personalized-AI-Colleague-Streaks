"""
Migration script to add diamonds and last_diamond_milestone columns to the user table.
Run this script once to update your database schema.
"""
import sqlite3
import os
import json

def migrate_database():
    # Get database path from config
    with open('config.json', 'r') as config_file:
        config = json.load(config_file)
    
    db_uri = config['SQLALCHEMY_DATABASE_URI']
    if db_uri.startswith('sqlite:///'):
        db_path = db_uri.replace('sqlite:///', '')
        if not os.path.isabs(db_path):
            db_path = os.path.join(os.path.dirname(__file__), db_path)
    else:
        print("This migration script only works with SQLite databases.")
        return
    
    if not os.path.exists(db_path):
        print(f"Database file not found at: {db_path}")
        return
    
    print(f"Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(user)")
        columns = [row[1] for row in cursor.fetchall()]
        
        # Add diamonds column if it doesn't exist
        if 'diamonds' not in columns:
            print("Adding 'diamonds' column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN diamonds INTEGER DEFAULT 0")
            print("✓ Added 'diamonds' column")
        else:
            print("✓ 'diamonds' column already exists")
        
        # Add last_diamond_milestone column if it doesn't exist
        if 'last_diamond_milestone' not in columns:
            print("Adding 'last_diamond_milestone' column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN last_diamond_milestone INTEGER DEFAULT 0")
            print("✓ Added 'last_diamond_milestone' column")
        else:
            print("✓ 'last_diamond_milestone' column already exists")
        
        # Update existing users to have default values
        cursor.execute("UPDATE user SET diamonds = 0 WHERE diamonds IS NULL")
        cursor.execute("UPDATE user SET last_diamond_milestone = 0 WHERE last_diamond_milestone IS NULL")
        
        conn.commit()
        print("\n✓ Migration completed successfully!")
        print("The database schema has been updated.")
        
    except sqlite3.Error as e:
        print(f"Error during migration: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_database()

