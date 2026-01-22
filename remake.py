import os
import time
import google.generativeai as genai
from PIL import Image
from dotenv import load_dotenv

# Load key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("❌ Error: GEMINI_API_KEY not found in .env")
    exit(1)

genai.configure(api_key=api_key)

# Configuration
INPUT_DIR = "imagens"
OUTPUT_DIR = "output_remade"
PROMPT_EXTRA = "Cinematic lighting, high resolution, photorealistic, 8k, detailed texture, 16:9 wide shot"

def setup():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

def remake_image(filename):
    filepath = os.path.join(INPUT_DIR, filename)
    print(f"\n🎨 Processing: {filename}")
    
    try:
        # 1. Describe the image (Reverse Prompting)
        # We use Gemini 1.5 Flash for fast analysis
        vision_model = genai.GenerativeModel('gemini-1.5-flash')
        
        with Image.open(filepath) as img:
             analysis_response = vision_model.generate_content([
                "Describe this image in great detail so that an AI image generator can recreate it perfectly. Focus on the main subject, background, lighting, artistic style, and colors. Output ONLY the prompt description.",
                img
            ])
            
        description = analysis_response.text.strip()
        print(f"   👁️  Description: {description[:100]}...")
        
        # 2. Combine with User Style Prompt
        full_prompt = f"{description}. {PROMPT_EXTRA}"
        
        # 3. Generate New Image (Imagen 3)
        # Note: This requires the account to have access to Imagen 3 on AI Studio.
        # IF this fails, we will catch it.
        print("   🖌️  Generating 16:9 version...")
        
        # Trying the 'imagen-3.0-generate-001' model
        # Note: The library access pattern for Imagen in Google Gen AI SDK might vary purely by model string in generate_content (rare) 
        # or via a specific client. 
        # Standard public AI Studio API currently is mostly text/multimodal-in.
        # However, let's try the standard pattern for image generation model if it exists in the user's SDK version.
        
        # Using a fallback pattern if the direct class isn't available:
        # Some versions use genai.ImageGenerationModel
        try:
            imagen_model = genai.ImageGenerationModel("imagen-3.0-generate-001")
            result = imagen_model.generate_images(
                prompt=full_prompt,
                number_of_images=1,
                aspect_ratio="16:9"
            )
            
            # Save
            new_filename = f"remake_{os.path.splitext(filename)[0]}.png"
            save_path = os.path.join(OUTPUT_DIR, new_filename)
            result.images[0].save(save_path)
            print(f"   ✅ Saved: {save_path}")
            
        except AttributeError:
             print("   ⚠️  Your `google-generativeai` library or API key might not support direct Image Generation (Imagen 3) yet.")
             print("   💾 Saving the PROMPT instead so you can use it elsewhere.")
             with open(os.path.join(OUTPUT_DIR, f"{filename}.txt"), "w") as f:
                 f.write(full_prompt)
                 
        except Exception as e:
            print(f"   ❌ Generation failed: {e}")
            print(f"   (This feature depends on your API Key's access to Imagen 3)")

    except Exception as e:
        print(f"   ❌ Error analyzing image: {e}")

def main():
    setup()
    valid_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
    files = [f for f in os.listdir(INPUT_DIR) if os.path.splitext(f)[1].lower() in valid_extensions]
    
    if not files:
        print("No images found.")
        return

    for f in files:
        remake_image(f)
        time.sleep(2) # Avoid rate limits

if __name__ == "__main__":
    main()
