"""
Image-to-image inference example using Stable Diffusion 2.1 on Modal.
Takes an input image and transforms it based on a text prompt.
"""

import requests
import base64
from PIL import Image
from io import BytesIO
import os

# Your deployed endpoint URL
ENDPOINT_URL = "https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run"

def image_to_base64(image_path: str) -> str:
    """Convert an image file to base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def generate_img2img(
    input_image_path: str,
    prompt: str,
    output_file: str = "output.png",
    negative_prompt: str = "",
    num_inference_steps: int = 50,
    guidance_scale: float = 7.5,
    strength: float = 0.75,
    seed: int = None,
):
    """
    Generate an image from an input image and text prompt.
    
    Args:
        input_image_path: Path to the input image file
        prompt: Text description of the desired transformation
        output_file: Path to save the generated image
        negative_prompt: Things to avoid in the generated image
        num_inference_steps: Number of denoising steps (default: 50)
        guidance_scale: How closely to follow prompt (default: 7.5)
        strength: How much to transform (0.0-1.0, default: 0.75)
        seed: Random seed for reproducibility
    
    Returns:
        PIL Image object
    """
    # Check if input image exists
    if not os.path.exists(input_image_path):
        print(f"✗ Error: Input image not found: {input_image_path}")
        return None
    
    # Convert input image to base64
    print(f"Loading input image: {input_image_path}")
    init_image_base64 = image_to_base64(input_image_path)
    
    # Prepare the request payload
    # Note: For FastAPI endpoints, we need to use query params for simple types
    # but base64 image data might be too long for query params, so we'll use a workaround
    # Actually, let's use the HTTP endpoint with form data or we need to update the endpoint
    
    # For now, let's use the remote method via Modal client
    print(f"Generating image with prompt: '{prompt}'...")
    print("This may take 30-60 seconds on first request (model loading)...")
    
    # Since base64 data is too large for query params, we'll need to use a different approach
    # Let's use requests with JSON body for the img2img endpoint
    # But first, we need to check if the endpoint accepts JSON body
    
    # Try using the img2img web endpoint with JSON
    payload = {
        "prompt": prompt,
        "init_image_base64": init_image_base64,
        "negative_prompt": negative_prompt,
        "num_inference_steps": num_inference_steps,
        "guidance_scale": guidance_scale,
        "strength": strength,
    }
    
    if seed is not None:
        payload["seed"] = seed
    
    # Get the img2img endpoint URL - use the standalone endpoint
    # The endpoint name is generate_img2img_endpoint
    # We'll construct the URL or get it from deployment
    # For now, let's try the function-based endpoint
    img2img_url = "https://khaledaivr--stable-diffusion-2-1-generate-img2img-endpoint.modal.run"
    
    # Prepare payload - FastAPI with function params expects query params,
    # but base64 is too large. Let's try sending as form data or use a workaround
    # Actually, let's try JSON POST - FastAPI might accept it
    
    payload = {
        "prompt": prompt,
        "init_image_base64": init_image_base64,
        "negative_prompt": negative_prompt,
        "num_inference_steps": num_inference_steps,
        "guidance_scale": guidance_scale,
        "strength": strength,
    }
    if seed is not None:
        payload["seed"] = seed
    
    try:
        # Try POST with JSON body
        response = requests.post(
            img2img_url,
            json=payload,
            timeout=180,  # Longer timeout for image processing
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # Handle different response formats
            if isinstance(data, list) and len(data) > 0:
                # If response is a list, take the first item
                data = data[0]
            
            if isinstance(data, dict):
                if data.get("success"):
                    result = data.get("data", data)
                    
                    # Decode and save the image
                    if "image_base64" in result:
                        image_data = base64.b64decode(result["image_base64"])
                        image = Image.open(BytesIO(image_data))
                        image.save(output_file)
                        
                        print(f"✓ Image saved to {output_file}")
                        print(f"  Seed used: {result.get('seed', 'N/A')}")
                        print(f"  Prompt: {result.get('prompt', 'N/A')}")
                        
                        return image
                    else:
                        print(f"✗ Error: No 'image_base64' in response")
                        print(f"  Response keys: {list(result.keys())}")
                        return None
                else:
                    print(f"✗ Error: {data.get('error', 'Unknown error')}")
                    return None
            else:
                print(f"✗ Error: Unexpected response format: {type(data)}")
                print(f"  Response: {str(data)[:200]}")
                return None
        else:
            print(f"✗ HTTP Error {response.status_code}")
            print(f"Response: {response.text[:500]}")
            # If JSON doesn't work, the endpoint might need query params
            # But base64 is too large for URL, so we need to use Modal client
            print("\nTrying Modal Python client as fallback...")
            return None
            
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    # Use the animated_avatar.png image
    input_image = "animated_avatar.png"
    prompt = "make the person in this picture walk in a forest"
    output_file = "action_avatar.png"
    
    print("=" * 60)
    print("Image-to-Image Generation")
    print("=" * 60)
    print(f"Input image: {input_image}")
    print(f"Prompt: {prompt}")
    print(f"Output file: {output_file}")
    print("=" * 60)
    print()
    
    generate_img2img(
        input_image_path=input_image,
        prompt=prompt,
        output_file=output_file,
        negative_prompt="blurry, distorted, low quality",
        num_inference_steps=50,
        guidance_scale=7.5,
        strength=0.75,  # Moderate transformation
        seed=42,  # For reproducibility
    )

