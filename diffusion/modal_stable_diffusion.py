"""
Modal deployment for Stable Diffusion 2.1
This file hosts the Stable Diffusion 2.1 model on Modal AI for inference.
"""

import modal
from io import BytesIO
import base64

# Create a Modal app
app = modal.App("stable-diffusion-2-1")

# Define the image with all necessary dependencies
image = (
    modal.Image.debian_slim(python_version="3.10")
    .pip_install(
        "torch",
        "diffusers",
        "transformers",
        "accelerate",
        "scipy",
        "safetensors",
        "pillow",
        "xformers",  # For memory efficient attention
        "fastapi[standard]",  # Required for web endpoints
    )
)

# Define a volume to cache the model (optional but recommended)
volume = modal.Volume.from_name("stable-diffusion-cache", create_if_missing=True)

@app.cls(
    image=image,
    gpu="A10G",  # Use A10G GPU for inference
    volumes={"/cache": volume},
    scaledown_window=300,  # Keep container alive for 5 minutes
    timeout=600,  # 10 minute timeout for inference
)
class StableDiffusionModel:
    def __init__(self):
        """Initialize the Stable Diffusion model."""
        import torch
        from diffusers import StableDiffusionPipeline, StableDiffusionImg2ImgPipeline, DPMSolverMultistepScheduler
        
        model_id = "stabilityai/stable-diffusion-2-1"
        
        # Load the text-to-image pipeline
        print("Loading Stable Diffusion 2.1 model...")
        self.pipe = StableDiffusionPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            cache_dir="/cache",
        )
        
        # Load the image-to-image pipeline
        self.img2img_pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
            model_id,
            torch_dtype=torch.float16,
            cache_dir="/cache",
        )
        
        # Use DPMSolverMultistepScheduler for better performance
        scheduler = DPMSolverMultistepScheduler.from_config(self.pipe.scheduler.config)
        self.pipe.scheduler = scheduler
        self.img2img_pipe.scheduler = scheduler
        
        # Enable memory efficient attention if available
        try:
            self.pipe.enable_attention_slicing()
            self.img2img_pipe.enable_attention_slicing()
        except:
            pass
        
        # Move to GPU
        self.pipe = self.pipe.to("cuda")
        self.img2img_pipe = self.img2img_pipe.to("cuda")
        print("Model loaded successfully!")

    def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        width: int = 768,
        height: int = 768,
        seed: int = None,
    ):
        """
        Generate an image from a text prompt.
        
        Args:
            prompt: Text description of the image to generate
            negative_prompt: Things to avoid in the generated image
            num_inference_steps: Number of denoising steps (more = better quality, slower)
            guidance_scale: How closely to follow the prompt (higher = more adherence)
            width: Image width (default 768 for SD 2.1)
            height: Image height (default 768 for SD 2.1)
            seed: Random seed for reproducibility (None for random)
        
        Returns:
            Dictionary with 'image_base64' (base64 encoded PNG) and 'seed' (used seed)
        """
        # Set seed if provided
        import torch
        generator = None
        if seed is not None:
            generator = torch.Generator(device="cuda").manual_seed(seed)
        
        # Generate image
        print(f"Generating image for prompt: {prompt}")
        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt if negative_prompt else None,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            width=width,
            height=height,
            generator=generator,
        )
        
        image = result.images[0]
        
        # Convert to base64
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        
        # Get the actual seed used
        actual_seed = seed
        if actual_seed is None and generator is not None:
            actual_seed = generator.initial_seed()
        
        return {
            "image_base64": image_base64,
            "seed": actual_seed,
            "prompt": prompt,
        }

    @modal.fastapi_endpoint(method="POST")
    def generate_web(
        self,
        prompt: str,
        negative_prompt: str = "",
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        width: int = 768,
        height: int = 768,
        seed: int = None,
    ):
        """
        Web endpoint for image generation via HTTP POST.
        Accepts JSON body with prompt and optional parameters.
        """
        try:
            # Call generate method directly (we're already in the container)
            result = self.generate(
                prompt=prompt,
                negative_prompt=negative_prompt,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                width=width,
                height=height,
                seed=seed,
            )
            return {
                "success": True,
                "data": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }, 500

    def generate_img2img(
        self,
        prompt: str,
        init_image_base64: str,
        negative_prompt: str = "",
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        strength: float = 0.75,
        seed: int = None,
    ):
        """
        Generate an image from an input image and text prompt (image-to-image).
        
        Args:
            prompt: Text description of the desired transformation
            init_image_base64: Base64 encoded input image
            negative_prompt: Things to avoid in the generated image
            num_inference_steps: Number of denoising steps
            guidance_scale: How closely to follow the prompt
            strength: How much to transform the image (0.0-1.0, higher = more transformation)
            seed: Random seed for reproducibility
        
        Returns:
            Dictionary with 'image_base64' (base64 encoded PNG) and 'seed' (used seed)
        """
        from PIL import Image
        import torch
        
        # Decode the input image
        init_image_data = base64.b64decode(init_image_base64)
        init_image = Image.open(BytesIO(init_image_data)).convert("RGB")
        
        # Set seed if provided
        generator = None
        if seed is not None:
            generator = torch.Generator(device="cuda").manual_seed(seed)
        
        # Generate image
        print(f"Generating image-to-image for prompt: {prompt}")
        result = self.img2img_pipe(
            prompt=prompt,
            image=init_image,
            negative_prompt=negative_prompt if negative_prompt else None,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            strength=strength,
            generator=generator,
        )
        
        image = result.images[0]
        
        # Convert to base64
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        image_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
        
        # Get the actual seed used
        actual_seed = seed
        if actual_seed is None and generator is not None:
            actual_seed = generator.initial_seed()
        
        return {
            "image_base64": image_base64,
            "seed": actual_seed,
            "prompt": prompt,
        }

    @modal.method()
    def generate_remote(
        self,
        prompt: str,
        negative_prompt: str = "",
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        width: int = 768,
        height: int = 768,
        seed: int = None,
    ):
        """
        Remote method for generating images (for programmatic access).
        This is the same as generate() but can be called remotely.
        """
        return self.generate(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            width=width,
            height=height,
            seed=seed,
        )

    @modal.method()
    def generate_img2img_remote(
        self,
        prompt: str,
        init_image_base64: str,
        negative_prompt: str = "",
        num_inference_steps: int = 50,
        guidance_scale: float = 7.5,
        strength: float = 0.75,
        seed: int = None,
    ):
        """
        Remote method for image-to-image generation.
        """
        return self.generate_img2img(
            prompt=prompt,
            init_image_base64=init_image_base64,
            negative_prompt=negative_prompt,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            strength=strength,
            seed=seed,
        )

    @modal.fastapi_endpoint(method="POST")
    def generate_img2img_web(self, body: dict = None):
        """
        Web endpoint for image-to-image generation.
        Accepts JSON body with all parameters.
        Note: Modal's FastAPI endpoints may need the body parameter to be explicitly handled.
        """
        from pydantic import BaseModel
        from typing import Optional
        
        class Img2ImgRequest(BaseModel):
            prompt: str
            init_image_base64: str
            negative_prompt: str = ""
            num_inference_steps: int = 50
            guidance_scale: float = 7.5
            strength: float = 0.75
            seed: Optional[int] = None
        
        try:
            # If body is None, try to get from request (for Modal's FastAPI integration)
            if body is None:
                # Modal might pass it differently, try to get from the request context
                from fastapi import Request
                try:
                    # This might not work in Modal's context, but let's try
                    import inspect
                    frame = inspect.currentframe()
                    # Actually, let's just require body to be passed
                    raise ValueError("Request body is required")
                except:
                    raise ValueError("Request body is required. Send JSON body with all parameters.")
            
            # Parse as Pydantic model
            req = Img2ImgRequest(**body)
            
            result = self.generate_img2img(
                prompt=req.prompt,
                init_image_base64=req.init_image_base64,
                negative_prompt=req.negative_prompt,
                num_inference_steps=req.num_inference_steps,
                guidance_scale=req.guidance_scale,
                strength=req.strength,
                seed=req.seed,
            )
            return {
                "success": True,
                "data": result
            }
        except Exception as e:
            import traceback
            error_msg = str(e)
            traceback.print_exc()
            return {
                "success": False,
                "error": error_msg
            }, 500

# Standalone function endpoint for img2img that properly handles JSON
@app.function(
    image=image,
    gpu="A10G",
    volumes={"/cache": volume},
    scaledown_window=300,
    timeout=600,
)
@modal.fastapi_endpoint(method="POST")
def generate_img2img_endpoint(request: dict):
    """
    Standalone endpoint for image-to-image generation.
    Properly handles JSON body.
    """
    from pydantic import BaseModel
    from typing import Optional
    
    class Img2ImgRequest(BaseModel):
        prompt: str
        init_image_base64: str
        negative_prompt: str = ""
        num_inference_steps: int = 50
        guidance_scale: float = 7.5
        strength: float = 0.75
        seed: Optional[int] = None
    
    try:
        # Parse request
        req = Img2ImgRequest(**request)
        
        # Initialize model (will be cached)
        model = StableDiffusionModel()
        
        # Generate image
        result = model.generate_img2img(
            prompt=req.prompt,
            init_image_base64=req.init_image_base64,
            negative_prompt=req.negative_prompt,
            num_inference_steps=req.num_inference_steps,
            guidance_scale=req.guidance_scale,
            strength=req.strength,
            seed=req.seed,
        )
        
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback.print_exc()
        return {
            "success": False,
            "error": error_msg
        }, 500

@app.local_entrypoint()
def main():
    """Local entrypoint for testing."""
    model = StableDiffusionModel()
    
    # Example usage
    result = model.generate_remote.remote(
        prompt="a photo of an astronaut riding a horse on mars",
        num_inference_steps=50,
        guidance_scale=7.5,
    )
    
    print(f"Generated image with seed: {result['seed']}")
    print(f"Image size: {len(result['image_base64'])} bytes (base64)")

