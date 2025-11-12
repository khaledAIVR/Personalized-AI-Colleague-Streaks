"""
Example script for performing inference with the deployed Stable Diffusion 2.1 model on Modal.
"""

import modal
import base64
from PIL import Image
from io import BytesIO
import requests

# Method 1: Using Modal Python Client (Recommended)
def inference_with_modal_client():
    """Generate an image using Modal's Python client."""
    print("Generating image using Modal Python client...")
    
    # Connect to your deployed app
    app = modal.App.lookup("stable-diffusion-2-1", create_if_missing=False)
    
    # Access the class and call the method directly
    # The class is available as an attribute on the app
    result = app.StableDiffusionModel.generate_remote.remote(
        prompt="a photo of an astronaut riding a horse on mars",
        negative_prompt="blurry, low quality",
        num_inference_steps=50,
        guidance_scale=7.5,
        width=768,
        height=768,
        seed=42,  # Optional: for reproducibility
    )
    
    # Decode the base64 image
    image_data = base64.b64decode(result["image_base64"])
    image = Image.open(BytesIO(image_data))
    
    # Save the image
    output_path = "generated_image.png"
    image.save(output_path)
    print(f"✓ Image saved to {output_path}")
    print(f"  Seed used: {result['seed']}")
    print(f"  Prompt: {result['prompt']}")
    
    return result

# Method 2: Using HTTP API
def inference_with_http_api():
    """Generate an image using HTTP POST request."""
    print("Generating image using HTTP API...")
    
    # Your web endpoint URL (from deployment output)
    url = "https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run"
    
    # Request payload
    payload = {
        "prompt": "a beautiful sunset over mountains, cinematic lighting",
        "negative_prompt": "blurry, distorted, low quality",
        "num_inference_steps": 50,
        "guidance_scale": 7.5,
        "width": 768,
        "height": 768,
        "seed": 123  # Optional
    }
    
    # Make the request
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        data = response.json()
        if data.get("success"):
            result = data["data"]
            
            # Decode the base64 image
            image_data = base64.b64decode(result["image_base64"])
            image = Image.open(BytesIO(image_data))
            
            # Save the image
            output_path = "generated_image_http.png"
            image.save(output_path)
            print(f"✓ Image saved to {output_path}")
            print(f"  Seed used: {result['seed']}")
            print(f"  Prompt: {result['prompt']}")
            
            return result
        else:
            print(f"✗ Error: {data.get('error')}")
    else:
        print(f"✗ HTTP Error {response.status_code}: {response.text}")
    
    return None

# Method 3: Simple function for quick inference
def quick_inference(prompt: str, output_file: str = "output.png", **kwargs):
    """
    Quick inference function.
    
    Args:
        prompt: Text description of the image
        output_file: Path to save the generated image
        **kwargs: Additional parameters (num_inference_steps, guidance_scale, width, height, seed, negative_prompt)
    
    Returns:
        PIL Image object
    """
    app = modal.App.lookup("stable-diffusion-2-1", create_if_missing=False)
    
    # Default parameters
    params = {
        "prompt": prompt,
        "num_inference_steps": kwargs.get("num_inference_steps", 50),
        "guidance_scale": kwargs.get("guidance_scale", 7.5),
        "width": kwargs.get("width", 768),
        "height": kwargs.get("height", 768),
    }
    
    if "negative_prompt" in kwargs:
        params["negative_prompt"] = kwargs["negative_prompt"]
    if "seed" in kwargs:
        params["seed"] = kwargs["seed"]
    
    print(f"Generating image: '{prompt}'...")
    result = app.StableDiffusionModel.generate_remote.remote(**params)
    
    # Decode and save
    image_data = base64.b64decode(result["image_base64"])
    image = Image.open(BytesIO(image_data))
    image.save(output_file)
    
    print(f"✓ Saved to {output_file}")
    return image

if __name__ == "__main__":
    # Example 1: Using Modal client
    print("=" * 60)
    print("Example 1: Modal Python Client")
    print("=" * 60)
    inference_with_modal_client()
    
    print("\n")
    
    # Example 2: Using HTTP API (requires requests library)
    try:
        print("=" * 60)
        print("Example 2: HTTP API")
        print("=" * 60)
        inference_with_http_api()
    except ImportError:
        print("Note: Install 'requests' library to use HTTP API method")
        print("  pip install requests")
    
    print("\n")
    
    # Example 3: Quick inference
    print("=" * 60)
    print("Example 3: Quick Inference Function")
    print("=" * 60)
    quick_inference(
        prompt="a futuristic city at night with neon lights",
        output_file="futuristic_city.png",
        num_inference_steps=30,
        guidance_scale=8.0,
        seed=999
    )

