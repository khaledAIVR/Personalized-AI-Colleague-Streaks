#!/usr/bin/env python3
"""
Challenge Generation Script
Generates personalized challenge images and motivational text for users.
Usage: python generate_challenge.py <user_id>
"""

import sys
import os
import argparse
import tempfile
import requests
from PIL import Image
from io import BytesIO

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from website import create_app, db
from website.models import User
from website.functions import upload_to_imgbb
from diffusion.img2img_inference import generate_img2img
from hf_inference import inference

# Hardcoded challenge list
CHALLENGES = [
    "take a walk in the forest",
    "Stretch Break",
    "Meditate Minute",
    "Yoga Flow",
    "Healthy Snack",
    "Meal Prep",
    "Breath Focus",
    "Balance Hold",
    "Posture Reset",
    "Hydration Boost"
]


def download_image_from_url(url, output_path):
    """Download an image from a URL and save it to a file."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Verify it's an image
        image = Image.open(BytesIO(response.content))
        image.save(output_path)
        print(f"✓ Downloaded avatar image from URL")
        return True
    except Exception as e:
        print(f"✗ Error downloading image from URL: {e}")
        return False


def generate_challenge_for_user(user_id, challenge_index=0):
    """
    Generate challenge image and motivational text for a user.
    
    Args:
        user_id: The user ID to generate challenge for
        challenge_index: Index of challenge to use (default: 0 for first challenge)
    """
    # Initialize Flask app
    app = create_app()
    
    with app.app_context():
        # Get user from database
        user = User.query.get(user_id)
        if not user:
            print(f"✗ Error: User with ID {user_id} not found")
            return False
        
        print(f"Generating challenge for user: {user.nickname} (ID: {user_id})")
        
        # Check if user has an avatar image
        if not user.img:
            print(f"✗ Error: User {user.nickname} does not have an avatar image")
            return False
        
        # Get challenge text
        if challenge_index >= len(CHALLENGES):
            print(f"✗ Error: Challenge index {challenge_index} is out of range")
            return False
        
        challenge_text = CHALLENGES[challenge_index]
        print(f"Using challenge: {challenge_text}")
        
        # Create temporary directory for files
        temp_dir = tempfile.mkdtemp()
        avatar_path = os.path.join(temp_dir, "avatar_temp.jpg")
        generated_image_path = os.path.join(temp_dir, "generated_challenge.png")
        
        try:
            # Download avatar image
            print("Downloading user avatar...")
            if not download_image_from_url(user.img, avatar_path):
                return False
            
            # Generate image using img2img
            print("Generating challenge image...")
            image_prompt = f"generate an image for the person in this image doing {challenge_text}"
            generated_image = generate_img2img(
                input_image_path=avatar_path,
                prompt=image_prompt,
                output_file=generated_image_path,
                negative_prompt="blurry, distorted, low quality, deformed",
                num_inference_steps=50,
                guidance_scale=7.5,
                strength=0.75
            )
            
            if not generated_image:
                print("✗ Error: Failed to generate image")
                return False
            
            print("✓ Challenge image generated successfully")
            
            # Upload generated image to ImgBB first
            print("Uploading image to ImgBB...")
            image_url = upload_to_imgbb(generated_image_path)
            
            if not image_url:
                print("✗ Error: Failed to upload image to ImgBB")
                return False
            
            print(f"✓ Image uploaded: {image_url}")
            
            # Generate motivational text using LLM
            print("Generating motivational text...")
            llm_prompt = f"rewrite this {challenge_text} in a very short and motivational way"
            motivational_text = None
            try:
                motivational_text = inference(
                    prompt=llm_prompt,
                    temperature=0.7,
                    max_tokens=100
                )
                # Clean up the response (remove any extra whitespace or quotes)
                motivational_text = motivational_text.strip().strip('"').strip("'")
                print(f"✓ Generated motivational text: {motivational_text}")
            except Exception as e:
                print(f"✗ Error generating motivational text: {e}")
                # Use a fallback text if LLM fails
                motivational_text = f"Time for {challenge_text.lower()}!"
                print(f"Using fallback text: {motivational_text}")
            
            # Only update database when BOTH image and text are ready
            if image_url and motivational_text:
                user.challenge_image_url = image_url
                user.challenge_motivational_text = motivational_text
                user.current_challenge_text = challenge_text
                db.session.commit()
                print("\n✓ Challenge generation completed successfully!")
                print(f"  Challenge: {challenge_text}")
                print(f"  Motivational text: {motivational_text}")
                print(f"  Image URL: {image_url}")
                return True
            else:
                print("✗ Error: Both image and text must be ready before updating database")
                return False
            
        except Exception as e:
            print(f"✗ Error during challenge generation: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        finally:
            # Clean up temporary files
            try:
                if os.path.exists(avatar_path):
                    os.remove(avatar_path)
                if os.path.exists(generated_image_path):
                    os.remove(generated_image_path)
                os.rmdir(temp_dir)
            except Exception as e:
                print(f"Warning: Could not clean up temporary files: {e}")


def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(
        description="Generate personalized challenge image and motivational text for a user"
    )
    parser.add_argument(
        "user_id",
        help="User ID to generate challenge for"
    )
    parser.add_argument(
        "--challenge-index",
        type=int,
        default=0,
        help="Index of challenge to use (default: 0 for first challenge)"
    )
    
    args = parser.parse_args()
    
    success = generate_challenge_for_user(args.user_id, args.challenge_index)
    
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()

