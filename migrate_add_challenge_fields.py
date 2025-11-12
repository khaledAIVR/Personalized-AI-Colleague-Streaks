"""
Migration script to add challenge_image_url, challenge_motivational_text, and current_challenge_text columns to the user table.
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
        
        # Add challenge_image_url column if it doesn't exist
        if 'challenge_image_url' not in columns:
            print("Adding 'challenge_image_url' column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN challenge_image_url VARCHAR(350)")
            print("✓ Added 'challenge_image_url' column")
        else:
            print("✓ 'challenge_image_url' column already exists")
        
        # Add challenge_motivational_text column if it doesn't exist
        if 'challenge_motivational_text' not in columns:
            print("Adding 'challenge_motivational_text' column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN challenge_motivational_text VARCHAR(500)")
            print("✓ Added 'challenge_motivational_text' column")
        else:
            print("✓ 'challenge_motivational_text' column already exists")
        
        # Add current_challenge_text column if it doesn't exist
        if 'current_challenge_text' not in columns:
            print("Adding 'current_challenge_text' column to user table...")
            cursor.execute("ALTER TABLE user ADD COLUMN current_challenge_text VARCHAR(100)")
            print("✓ Added 'current_challenge_text' column")
        else:
            print("✓ 'current_challenge_text' column already exists")
        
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

