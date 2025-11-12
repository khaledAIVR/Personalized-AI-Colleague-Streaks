"""
Simple example for inference with Stable Diffusion 2.1 on Modal.
This uses the HTTP API which is the most reliable method.
"""

import requests
import base64
from PIL import Image
from io import BytesIO

# Your deployed endpoint URL
ENDPOINT_URL = "https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run"

def generate_image(prompt: str, output_file: str = "output.png", **kwargs):
    """
    Generate an image from a text prompt.
    
    Args:
        prompt: Text description of the image to generate
        output_file: Path to save the generated image
        **kwargs: Optional parameters:
            - negative_prompt: Things to avoid
            - num_inference_steps: Number of steps (default: 50)
            - guidance_scale: How closely to follow prompt (default: 7.5)
            - width: Image width (default: 768)
            - height: Image height (default: 768)
            - seed: Random seed for reproducibility
    
    Returns:
        PIL Image object
    """
    # Prepare the request payload
    payload = {
        "prompt": prompt,
        "negative_prompt": kwargs.get("negative_prompt", ""),
        "num_inference_steps": kwargs.get("num_inference_steps", 50),
        "guidance_scale": kwargs.get("guidance_scale", 7.5),
        "width": kwargs.get("width", 768),
        "height": kwargs.get("height", 768),
    }
    
    # Add seed if provided
    if "seed" in kwargs:
        payload["seed"] = kwargs["seed"]
    
    print(f"Generating image: '{prompt}'...")
    print("This may take 30-60 seconds on first request (model loading)...")
    
    # FastAPI endpoints expect parameters as query parameters for POST requests
    # when using function parameters (not Pydantic models)
    response = requests.post(ENDPOINT_URL, params=payload, timeout=120)
    
    if response.status_code == 200:
        data = response.json()
        if data.get("success"):
            result = data["data"]
            
            # Decode the base64 image
            image_data = base64.b64decode(result["image_base64"])
            image = Image.open(BytesIO(image_data))
            
            # Save the image
            image.save(output_file)
            print(f"✓ Image saved to {output_file}")
            print(f"  Seed used: {result.get('seed', 'N/A')}")
            
            return image
        else:
            print(f"✗ Error: {data.get('error')}")
            return None
    else:
        print(f"✗ HTTP Error {response.status_code}: {response.text}")
        return None

if __name__ == "__main__":
    # Example 1: Simple generation
    print("=" * 60)
    print("Example 1: Simple Image Generation")
    print("=" * 60)
    generate_image(
        prompt="a photo of an astronaut riding a horse on mars",
        output_file="astronaut_horse.png"
    )
    
    print("\n")
    
    # Example 2: With more parameters
    print("=" * 60)
    print("Example 2: With Custom Parameters")
    print("=" * 60)
    generate_image(
        prompt="a beautiful sunset over mountains, cinematic lighting, high detail",
        negative_prompt="blurry, distorted, low quality",
        output_file="sunset_mountains.png",
        num_inference_steps=50,
        guidance_scale=8.0,
        seed=42  # Use same seed to get reproducible results
    )
    
    print("\n")
    
    # Example 3: Different style
    print("=" * 60)
    print("Example 3: Different Style")
    print("=" * 60)
    generate_image(
        prompt="a futuristic cyberpunk city at night with neon lights, rain, reflections",
        output_file="cyberpunk_city.png",
        width=768,
        height=768,
        guidance_scale=7.5
    )

