# backend/image_gen.py
import os
import requests
from PIL import Image, ImageDraw, ImageFont

# Optional: use diffusers if installed and GPU present
try:
    from diffusers import DiffusionPipeline, StableDiffusionPipeline
    SD_AVAILABLE = True
except Exception:
    SD_AVAILABLE = False

def enhance_caption_with_ollama(caption: str, style_hint: str):
    """Use Ollama to enhance image caption for better generation"""
    try:
        ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        ollama_model = os.getenv("OLLAMA_MODEL", "llama3:8b")
        
        prompt = f"""Improve this image caption to be more descriptive and suitable for AI image generation:

Original caption: {caption}
Style hint: {style_hint or 'professional technical illustration'}

Return only an enhanced, detailed caption that would help generate a clear, professional image. Keep it under 100 words."""

        response = requests.post(
            f"{ollama_url}/api/generate",
            json={
                "model": ollama_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "max_tokens": 150
                }
            },
            timeout=15
        )
        
        if response.status_code == 200:
            result = response.json()
            enhanced = result["response"].strip()
            return enhanced if enhanced else caption
        else:
            return caption
            
    except Exception as e:
        print(f"Caption enhancement with Ollama failed: {e}")
        return caption

def generate_image_for_caption(caption: str, style_hint: str, out_path: str):
    """
    Generate an image for the given caption. Uses AI if available, otherwise creates placeholder.
    """
    # Enhance caption with Ollama if available
    enhanced_caption = enhance_caption_with_ollama(caption, style_hint)
    
    # Try OpenAI DALL-E first if API key is available
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            return generate_with_dalle(enhanced_caption, style_hint, out_path)
        except Exception as e:
            print(f"DALL-E generation failed: {e}")
    
    # Try Stable Diffusion if available
    if SD_AVAILABLE:
        try:
            return generate_with_stable_diffusion(enhanced_caption, style_hint, out_path)
        except Exception as e:
            print(f"Stable Diffusion generation failed: {e}")

    # Fallback: create enhanced placeholder
    return create_placeholder_image(enhanced_caption, out_path)

def generate_with_dalle(caption: str, style_hint: str, out_path: str):
    """Generate image using OpenAI DALL-E"""
    import openai
    import requests
    
    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    prompt = f"{caption}"
    if style_hint:
        prompt += f", {style_hint}"
    prompt += ", professional technical illustration style"
    
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    
    # Download the generated image
    image_url = response.data[0].url
    image_response = requests.get(image_url)
    with open(out_path, 'wb') as f:
        f.write(image_response.content)
    
    return out_path

def generate_with_stable_diffusion(caption: str, style_hint: str, out_path: str):
    """Generate image using Stable Diffusion"""
    pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")
    prompt = f"{caption}. {style_hint or 'professional technical illustration'}"
    img = pipe(prompt, num_inference_steps=20).images[0]
    img.save(out_path)
    return out_path

def create_placeholder_image(caption: str, out_path: str):
    """Create an enhanced placeholder image"""
    img = Image.new("RGB", (800, 600), (245, 245, 245))
    d = ImageDraw.Draw(img)
    
    # Try to load a better font
    try:
        title_font = ImageFont.truetype("arial.ttf", 24)
        body_font = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
    
    # Draw border
    d.rectangle([(10, 10), (790, 590)], outline=(200, 200, 200), width=2)
    
    # Draw title
    d.text((20, 20), "Generated Image Placeholder", fill=(100, 100, 100), font=title_font)
    
    # Wrap and draw caption
    wrapped_lines = []
    words = caption.split()
    current_line = []
    for word in words:
        current_line.append(word)
        if len(' '.join(current_line)) > 70:  # Max chars per line
            wrapped_lines.append(' '.join(current_line[:-1]))
            current_line = [word]
    if current_line:
        wrapped_lines.append(' '.join(current_line))
    
    y_pos = 70
    for line in wrapped_lines[:15]:  # Max 15 lines
        d.text((20, y_pos), line, fill=(60, 60, 60), font=body_font)
        y_pos += 25
    
    # Add AI service notice
    d.text((20, 550), "Note: Set OPENAI_API_KEY in .env for AI-generated images", 
           fill=(120, 120, 120), font=body_font)
    
    img.save(out_path)
    return out_path
