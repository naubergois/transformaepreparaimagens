import os
import time
import json
import google.generativeai as genai
from PIL import Image
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def setup_directories():
    """Create necessary directories if they don't exist."""
    Path("imagens").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)

def configure_gemini():
    """Configures the Gemini API using the key from .env"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "sua_chave_aqui":
        print("❌ CRITICAL: GEMINI_API_KEY not found or invalid in .env file.")
        print("   Please open .env and paste your actual Google AI Studio key.")
        return False
    
    genai.configure(api_key=api_key)
    return True

def get_smart_crop_box(image_path, model):
    """
    Uses Gemini to identify the most important bounding box in the image.
    Returns: (ymin, xmin, ymax, xmax) normalized coordinates (0-1).
    """
    try:
        # Upload file to Gemini
        # For efficiency with many files, we might just upload the bytes directly if supported,
        # but the File API is robust for vision tasks.
        # However, for 'flash', we can often pass the image object directly in Python.
        
        pil_img = Image.open(image_path)
        
        prompt = """
        Analyze this image. I want to crop it to a 16:9 aspect ratio.
        Identify the bounding box of the MAIN SUBJECT or the most interesting part of the image.
        Return ONLY a JSON object with the coordinates in normalized format (0 to 1):
        { "ymin": float, "xmin": float, "ymax": float, "xmax": float }
        Do not include markdown formatting.
        """
        
        # Using Gemini 1.5 Flash (closest to "Nano" speed/efficiency)
        response = model.generate_content([prompt, pil_img])
        
        text = response.text.strip()
        # Clean up potential markdown code blocks
        if text.startswith("```"):
            text = text.strip("`").replace("json", "").strip()
            
        bbox = json.loads(text)
        return bbox.get("ymin"), bbox.get("xmin"), bbox.get("ymax"), bbox.get("xmax")

    except Exception as e:
        print(f"   ⚠️ Gemini analysis failed for {os.path.basename(image_path)}: {e}")
        print("      Falling back to Center Crop.")
        return None

def crop_smart_16_9(img, bbox):
    """
    Crops the image to 16:9, trying to keep the `bbox` visible.
    """
    width, height = img.size
    target_ratio = 16 / 9
    current_ratio = width / height

    # 1. Determine target dimensions (Crop to Fill)
    if current_ratio > target_ratio:
        # Image is wider than 16:9 - resize locally based on height
        crop_h = height
        crop_w = int(height * target_ratio)
    else:
        # Image is taller/narrower - resize locally based on width
        crop_w = width
        crop_h = int(width / target_ratio)

    # 2. Determine Crop Center
    # Default: Center of the image
    center_x = width / 2
    center_y = height / 2

    if bbox:
        # If we have a smart bbox, try to center on it
        ymin, xmin, ymax, xmax = bbox
        # Convert normalized to pixels
        b_ymin, b_xmin = ymin * height, xmin * width
        b_ymax, b_xmax = ymax * height, xmax * width
        
        # Center of the bbox
        b_center_x = (b_xmin + b_xmax) / 2
        b_center_y = (b_ymin + b_ymax) / 2
        
        # Use bbox center, but clamp so crop rectangle stays within image
        # Half dimensions of the crop box
        half_w = crop_w / 2
        half_h = crop_h / 2
        
        # Clamp X
        min_x = half_w
        max_x = width - half_w
        center_x = max(min_x, min(b_center_x, max_x))
        
        # Clamp Y
        min_y = half_h
        max_y = height - half_h
        center_y = max(min_y, min(b_center_y, max_y))

    # 3. Calculate Coordinates
    left = int(center_x - (crop_w / 2))
    top = int(center_y - (crop_h / 2))
    right = int(center_x + (crop_w / 2))
    bottom = int(center_y + (crop_h / 2))

    return img.crop((left, top, right, bottom))


def main():
    setup_directories()
    
    if not configure_gemini():
        return

    # Using Gemini 3 Pro as requested
    model = genai.GenerativeModel('gemini-3-pro-preview')
    
    input_dir = "imagens"
    output_dir = "output"
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
    files_processed = 0
    
    print("🚀 Starting Smart Image Transformation (16:9) with Gemini...")
    
    files = [f for f in os.listdir(input_dir) if os.path.splitext(f)[1].lower() in valid_extensions]
    
    if not files:
        print(f"⚠️  No images found in '{input_dir}'. Please add images and run again.")
        return

    for filename in files:
        filepath = os.path.join(input_dir, filename)
        print(f"\n🔍 Analyzing {filename}...")
        
        try:
            # 1. Get Smart Crop Coordinates
            bbox = get_smart_crop_box(filepath, model)
            
            if bbox:
                print("   ✅ Subject detected.")
            
            # 2. Crop
            with Image.open(filepath) as img:
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                final_img = crop_smart_16_9(img, bbox)
                
                # 3. Save
                save_path = os.path.join(output_dir, filename)
                final_img.save(save_path, quality=95)
                print(f"   💾 Saved to {save_path}")
                files_processed += 1
                
        except Exception as e:
            print(f"❌ Critical error on {filename}: {e}")
            
        # Rate limit safety for free tier
        time.sleep(1) 
        
    print(f"\n✨ Done! {files_processed} images processed.")

if __name__ == "__main__":
    main()
