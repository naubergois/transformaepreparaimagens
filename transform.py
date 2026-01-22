import os
from PIL import Image
from pathlib import Path

def setup_directories():
    """Create necessary directories if they don't exist."""
    Path("imagens").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)

def get_target_dimensions(width, height):
    """
    Calculate target dimensions for a 16:9 aspect ratio 
    that covers the original image (Crop to Fill).
    """
    target_ratio = 16 / 9
    current_ratio = width / height

    if current_ratio > target_ratio:
        # Image is wider than 16:9 - resize based on height
        new_height = height
        new_width = int(height * target_ratio)
    else:
        # Image is taller than 16:9 - resize based on width
        new_width = width
        new_height = int(width / target_ratio)
        
    return new_width, new_height

def transform_image(image_path, output_dir):
    """
    Reads an image, crops it to 16:9 aspect ratio (center crop),
    and saves it to the output directory.
    """
    try:
        with Image.open(image_path) as img:
            # Convert to RGB if necessary (e.g. for PNGs with transparency if saving as JPG)
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            width, height = img.size
            target_w, target_h = get_target_dimensions(width, height)
            
            # Calculate coordinates for center crop
            left = (width - target_w) / 2
            top = (height - target_h) / 2
            right = (width + target_w) / 2
            bottom = (height + target_h) / 2
            
            # Crop
            img_cropped = img.crop((left, top, right, bottom))
            
            # Save
            filename = os.path.basename(image_path)
            # Ensure extension is consistent or keep original. Let's keep original but generic.
            save_path = os.path.join(output_dir, filename)
            
            # If user wants specific size (e.g. 1920x1080), they can resize after crop.
            # For now, we just change aspect ratio (high quality).
            
            img_cropped.save(save_path, quality=95)
            print(f"✅ Processed: {filename} ({width}x{height} -> {int(target_w)}x{int(target_h)})")
            
    except Exception as e:
        print(f"❌ Error processing {image_path}: {e}")

def main():
    setup_directories()
    
    input_dir = "imagens"
    output_dir = "output"
    
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}
    files_processed = 0
    
    print("🚀 Starting image transformation to 16:9...")
    
    files = [f for f in os.listdir(input_dir) if os.path.splitext(f)[1].lower() in valid_extensions]
    
    if not files:
        print(f"⚠️  No images found in '{input_dir}'. Please add images and run again.")
        return

    for filename in files:
        filepath = os.path.join(input_dir, filename)
        transform_image(filepath, output_dir)
        files_processed += 1
        
    print(f"\n✨ Done! {files_processed} images saved to '{output_dir}'.")

if __name__ == "__main__":
    main()
