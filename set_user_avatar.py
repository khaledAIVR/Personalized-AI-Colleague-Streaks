#!/usr/bin/env python3
"""
Script to set a user's avatar image by uploading to ImgBB.
Usage: python set_user_avatar.py <user_id> <image_path>
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from website import create_app, db
from website.models import User
from website.functions import upload_to_imgbb

def set_user_avatar(user_id, image_path):
    """Set a user's avatar by uploading image to ImgBB."""
    app = create_app()
    
    with app.app_context():
        user = User.query.get(user_id)
        if not user:
            print(f"✗ Error: User with ID {user_id} not found")
            return False
        
        if not os.path.exists(image_path):
            print(f"✗ Error: Image file not found: {image_path}")
            return False
        
        print(f"Uploading image for user: {user.nickname}...")
        image_url = upload_to_imgbb(image_path)
        
        if not image_url:
            print("✗ Error: Failed to upload image to ImgBB")
            return False
        
        user.img = image_url
        db.session.commit()
        
        print(f"✓ Avatar set successfully!")
        print(f"  User: {user.nickname}")
        print(f"  Image URL: {image_url}")
        
        return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Set user avatar image")
    parser.add_argument("user_id", help="User ID")
    parser.add_argument("image_path", help="Path to image file")
    
    args = parser.parse_args()
    
    success = set_user_avatar(args.user_id, args.image_path)
    sys.exit(0 if success else 1)

