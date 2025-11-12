# Stable Diffusion 2.1 Modal Deployment

This directory contains a Modal deployment for the Stable Diffusion 2.1 model from Hugging Face.

## Setup

1. **Install Modal CLI:**
   ```bash
   pip install modal
   ```

2. **Authenticate with Modal:**
   ```bash
   modal token new
   ```
   This will open a browser window for authentication.

3. **Deploy the app:**
   ```bash
   modal deploy modal_stable_diffusion.py
   ```

4. **Or run it locally for testing:**
   ```bash
   modal run modal_stable_diffusion.py
   ```

## Usage

### Python Client

```python
import modal

# Connect to your deployed app
app = modal.App.lookup("stable-diffusion-2-1", create_if_missing=False)
model = app.StableDiffusionModel()

# Generate an image
result = model.generate_remote.remote(
    prompt="a photo of an astronaut riding a horse on mars",
    num_inference_steps=50,
    guidance_scale=7.5,
    width=768,
    height=768,
)

# Decode the base64 image
import base64
from PIL import Image
from io import BytesIO

image_data = base64.b64decode(result["image_base64"])
image = Image.open(BytesIO(image_data))
image.save("output.png")
```

### HTTP API

After deployment, Modal will provide you with a web endpoint URL. You can make POST requests to it:

```bash
curl -X POST https://your-username--stable-diffusion-2-1-generate-web.modal.run \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a photo of an astronaut riding a horse on mars",
    "num_inference_steps": 50,
    "guidance_scale": 7.5,
    "width": 768,
    "height": 768
  }'
```

The response will be:
```json
{
  "success": true,
  "data": {
    "image_base64": "iVBORw0KGgoAAAANS...",
    "seed": 12345,
    "prompt": "a photo of an astronaut riding a horse on mars"
  }
}
```

### Parameters

- `prompt` (required): Text description of the image to generate
- `negative_prompt` (optional): Things to avoid in the generated image
- `num_inference_steps` (default: 50): Number of denoising steps (more = better quality, slower)
- `guidance_scale` (default: 7.5): How closely to follow the prompt (higher = more adherence)
- `width` (default: 768): Image width in pixels
- `height` (default: 768): Image height in pixels
- `seed` (optional): Random seed for reproducibility

## Cost Considerations

- The deployment uses A10G GPUs which are charged per second of usage
- The container stays alive for 5 minutes after the last request (configurable)
- Model weights are cached in a Modal volume to avoid re-downloading

## Notes

- First request will be slower as the model loads
- The model uses about 6-8GB of GPU memory
- For better performance, consider using `xformers` (already included)
- The default scheduler is DPMSolverMultistepScheduler for faster inference

