# Inference Guide for Stable Diffusion 2.1 on Modal

This guide shows you how to perform inference (generate images) from your deployed Stable Diffusion 2.1 model.

## Prerequisites

Install required packages:
```bash
pip install modal pillow requests
```

## Method 1: Using Modal Python Client (Recommended)

This is the easiest and most efficient method.

```python
import modal
import base64
from PIL import Image
from io import BytesIO

# Connect to your deployed app
app = modal.App.lookup("stable-diffusion-2-1", create_if_missing=False)
model = app.StableDiffusionModel()

# Generate an image
result = model.generate_remote.remote(
    prompt="a photo of an astronaut riding a horse on mars",
    negative_prompt="blurry, low quality",  # Optional
    num_inference_steps=50,                # More steps = better quality, slower
    guidance_scale=7.5,                    # How closely to follow prompt (7-9 recommended)
    width=768,                             # Image width
    height=768,                            # Image height
    seed=42,                               # Optional: for reproducibility
)

# Decode and save the image
image_data = base64.b64decode(result["image_base64"])
image = Image.open(BytesIO(image_data))
image.save("output.png")

print(f"Image saved! Seed: {result['seed']}")
```

## Method 2: Using HTTP API

Use this method if you're calling from a different language or service.

### Using curl:
```bash
curl -X POST "https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run?prompt=a%20beautiful%20sunset%20over%20mountains&negative_prompt=blurry%2C%20distorted&num_inference_steps=50&guidance_scale=7.5&width=768&height=768&seed=123"
```

Or using query parameters more cleanly:
```bash
curl -G -X POST "https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run" \
  --data-urlencode "prompt=a beautiful sunset over mountains" \
  --data-urlencode "negative_prompt=blurry, distorted" \
  --data-urlencode "num_inference_steps=50" \
  --data-urlencode "guidance_scale=7.5" \
  --data-urlencode "width=768" \
  --data-urlencode "height=768" \
  --data-urlencode "seed=123"
```

### Using Python requests:
```python
import requests
import base64
from PIL import Image
from io import BytesIO

url = "https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run"

# FastAPI expects parameters as query parameters
params = {
    "prompt": "a beautiful sunset over mountains",
    "negative_prompt": "blurry, distorted",
    "num_inference_steps": 50,
    "guidance_scale": 7.5,
    "width": 768,
    "height": 768,
    "seed": 123  # Optional
}

response = requests.post(url, params=params, timeout=120)
data = response.json()

if data["success"]:
    result = data["data"]
    image_data = base64.b64decode(result["image_base64"])
    image = Image.open(BytesIO(image_data))
    image.save("output.png")
    print("Image saved!")
else:
    print(f"Error: {data['error']}")
```

### Using JavaScript/Node.js:
```javascript
const fetch = require('node-fetch');

const url = 'https://khaledaivr--stable-diffusion-2-1-stablediffusionmodel-ge-9ff9f7.modal.run';

const payload = {
  prompt: 'a beautiful sunset over mountains',
  num_inference_steps: 50,
  guidance_scale: 7.5,
  width: 768,
  height: 768
};

fetch(url, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(payload)
})
.then(res => res.json())
.then(data => {
  if (data.success) {
    // data.data.image_base64 contains the base64 encoded image
    console.log('Image generated!');
    // Save or display the image
  } else {
    console.error('Error:', data.error);
  }
});
```

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | **required** | Text description of the image to generate |
| `negative_prompt` | string | `""` | Things to avoid in the generated image |
| `num_inference_steps` | int | `50` | Number of denoising steps (20-100, more = better quality but slower) |
| `guidance_scale` | float | `7.5` | How closely to follow the prompt (1-20, 7-9 recommended) |
| `width` | int | `768` | Image width in pixels (512, 768, or 1024) |
| `height` | int | `768` | Image height in pixels (512, 768, or 1024) |
| `seed` | int | `None` | Random seed for reproducibility (optional) |

## Response Format

### Success Response:
```json
{
  "success": true,
  "data": {
    "image_base64": "iVBORw0KGgoAAAANS...",
    "seed": 12345,
    "prompt": "your prompt here"
  }
}
```

### Error Response:
```json
{
  "success": false,
  "error": "Error message here"
}
```

## Tips for Better Results

1. **Detailed Prompts**: Be specific about what you want
   - Good: "a photo of a red sports car on a mountain road at sunset, cinematic lighting, high detail"
   - Bad: "car"

2. **Negative Prompts**: Use to avoid unwanted elements
   - Examples: "blurry, distorted, low quality, watermark, text"

3. **Guidance Scale**: 
   - Lower (3-5): More creative, less strict
   - Medium (7-9): Balanced (recommended)
   - Higher (10-15): Very strict to prompt

4. **Inference Steps**:
   - 20-30: Fast, lower quality
   - 50: Good balance (recommended)
   - 100: Best quality, slowest

5. **Seeds**: Use the same seed with the same prompt to get reproducible results

## Running the Example Scripts

### Simple Inference (Recommended):
```bash
python simple_inference.py
```

This will generate 3 example images using the HTTP API method.

### Full Example (Multiple Methods):
```bash
python inference_example.py
```

This demonstrates different ways to call the API.

## Integration with Your Chat App

To integrate with your Flask chat app, you could add an endpoint like:

```python
from flask import request, jsonify
import modal
import base64
from io import BytesIO
from PIL import Image

@app.route('/generate-image', methods=['POST'])
def generate_image():
    data = request.json
    prompt = data.get('prompt')
    
    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400
    
    # Connect to Modal
    app_modal = modal.App.lookup("stable-diffusion-2-1", create_if_missing=False)
    model = app_modal.StableDiffusionModel()
    
    # Generate image
    result = model.generate_remote.remote(
        prompt=prompt,
        num_inference_steps=50,
        guidance_scale=7.5,
    )
    
    # Return the base64 image
    return jsonify({
        'success': True,
        'image_base64': result['image_base64'],
        'seed': result['seed']
    })
```

## Troubleshooting

1. **Connection Error**: Make sure you're authenticated with Modal (`modal token new`)
2. **Slow First Request**: The first request loads the model (takes ~30-60 seconds)
3. **Out of Memory**: Try reducing `width` and `height` or `num_inference_steps`
4. **Bad Results**: Experiment with different prompts, guidance_scale, and seeds

