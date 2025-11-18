python:
from PIL import Image
import os
import glob

def resize_and_convert_to_baseline_jpeg(input_path, output_path, target_size=(1280, 720), 
                                       quality=85, optimize=True, progressive=False):
    """
    Resize image to target dimensions and convert to baseline JPEG format
    
    Args:
        input_path: Input file path
        output_path: Output file path
        target_size: Target dimensions (width, height), defaults to (1280, 720)
        quality: JPEG quality (1-100), 85 is recommended for optimal balance
        optimize: Whether to optimize JPEG encoding
        progressive: Whether to generate progressive JPEG (set to False for baseline mode)
    """
    try:
        with Image.open(input_path) as img:
            # Convert to RGB mode (ensures compatibility with JPEG baseline standard)
            if img.mode != 'RGB':
                img = img.convert('RGB')
                print(f"  Converted image mode from {img.mode} to RGB")
            
            # Perform high-quality resizing
            resized_img = img.resize(target_size, Image.Resampling.LANCZOS)
            
            # Save as baseline JPEG format
            # progressive=False ensures baseline JPEG instead of progressive JPEG
            resized_img.save(output_path, 
                           format='JPEG',
                           quality=quality,
                           optimize=optimize,
                           progressive=progressive)  # Key parameter: set to False for baseline mode
            
            return True
            
    except Exception as e:
        print(f"Error processing file {input_path}: {str(e)}")
        return False

def batch_process_jpeg_images(target_size=(1280, 720), quality=85, output_suffix="_resized"):
    """
    Batch process JPEG images in current directory
    
    Args:
        target_size: Target dimensions (width, height)
        quality: JPEG quality parameter
        output_suffix: Output file suffix
    """
    # Supported file extensions
    extensions = ('*.jpg', '*.jpeg', '*.JPG', '*.JPEG', '*.png', '*.PNG')
    file_list = []
    
    # Get all matching image files in current directory
    for ext in extensions:
        file_list.extend(glob.glob(ext))
    
    if not file_list:
        print("No supported image files found in current directory.")
        return
    
    print(f"Found {len(file_list)} image files. Starting processing...")
    print(f"Target size: {target_size[0]}x{target_size[1]}")
    print(f"Output format: Baseline JPEG")
    print("-" * 50)
    
    processed_count = 0
    # Process each file in sequence
    for file_path in file_list:
        try:
            print(f"Processing: {os.path.basename(file_path)}")
            
            # Generate output filename
            filename, ext = os.path.splitext(file_path)
            output_path = f"{filename}{output_suffix}.jpg"
            
            # Process image
            success = resize_and_convert_to_baseline_jpeg(
                file_path, output_path, target_size, quality
            )
            
            if success:
                print(f"  ✓ Successfully converted: {os.path.basename(output_path)}")
                processed_count += 1
            else:
                print(f"  ✗ Processing failed: {os.path.basename(file_path)}")
                
        except Exception as e:
            print(f"Exception occurred while processing {file_path}: {str(e)}")
    
    print("-" * 50)
    print(f"Batch processing completed! Successfully processed {processed_count}/{len(file_list)} files.")

# Advanced feature: version with aspect ratio preservation
def resize_keep_aspect_ratio(input_path, output_path, max_size=(1280, 720), quality=85):
    """
    Resize while maintaining aspect ratio, then pad blank areas with black
    """
    try:
        with Image.open(input_path) as img:
            # Convert to RGB mode
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Calculate new dimensions preserving aspect ratio
            original_width, original_height = img.size
            target_width, target_height = max_size
            
            # Calculate scaling ratio
            ratio = min(target_width/original_width, target_height/original_height)
            new_size = (int(original_width * ratio), int(original_height * ratio))
            
            # Perform resizing
            resized_img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # Create canvas with target dimensions (black background)
            final_img = Image.new("RGB", max_size, (0, 0, 0))
            
            # Paste resized image in center
            paste_position = (
                (target_width - new_size[0]) // 2,
                (target_height - new_size[1]) // 2
            )
            final_img.paste(resized_img, paste_position)
            
            # Save as baseline JPEG format
            final_img.save(output_path, 
                         format='JPEG', 
                         quality=quality, 
                         optimize=True, 
                         progressive=False)
            return True
            
    except Exception as e:
        print(f"Error processing file {input_path}: {str(e)}")
        return False

if __name__ == "__main__":
    # Basic usage: direct scaling (may change aspect ratio)
    print("=== JPEG Image Batch Resizing and Conversion Tool ===")
    print("Mode 1: Direct scaling to 1280x720")
    print("Mode 2: Aspect ratio preserving scaling (with black borders)")
    
    choice = input("Select processing mode (1 or 2, default is 1): ").strip()
    
    if choice == "2":
        # Use aspect ratio preserving version
        extensions = ('*.jpg', '*.jpeg', '*.JPG', '*.JPEG', '*.png', '*.PNG')
        file_list = []
        for ext in extensions:
            file_list.extend(glob.glob(ext))
        
        processed_count = 0
        for file_path in file_list:
            filename, ext = os.path.splitext(file_path)
            output_path = f"{filename}_resized_keep_ratio.jpg"
            
            success = resize_keep_aspect_ratio(file_path, output_path)
            if success:
                print(f"Successfully processed: {os.path.basename(file_path)}")
                processed_count += 1
        
        print(f"Aspect ratio preserving processing completed! Successfully processed {processed_count} files.")
    else:
        # Default to direct scaling mode
        batch_process_jpeg_images()
