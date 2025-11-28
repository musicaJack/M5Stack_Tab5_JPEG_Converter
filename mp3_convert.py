import os
import subprocess
from pathlib import Path

def batch_convert_mp3_enhanced():
    """
    Enhanced batch conversion, specifically handles MP3 files containing cover images
    """
    current_dir = Path.cwd()
    mp3_files = list(current_dir.glob("*.mp3"))
    
    # Exclude already converted files
    mp3_files = [f for f in mp3_files if not f.name.endswith('_fixed.mp3')]
    
    if not mp3_files:
        print("No MP3 files found for conversion in current directory")
        return
    
    print(f"Found {len(mp3_files)} MP3 files to convert")
    
    success_count = 0
    failed_files = []
    
    for i, mp3_file in enumerate(mp3_files, 1):
        try:
            output_file = mp3_file.with_name(f"{mp3_file.stem}_fixed.mp3")
            
            print(f"[{i}/{len(mp3_files)}] Converting: {mp3_file.name}")
            
            # Optimized conversion parameters for MP3 files containing cover images
            command = [
                'ffmpeg', '-i', str(mp3_file),
                '-map', '0:a',          # Only process audio stream, ignore cover image stream
                '-c:a', 'libmp3lame',
                '-b:a', '128k',
                '-ar', '44100',
                '-ac', '1',
                '-write_xing', '0',     # Disable Xing header for better compatibility
                '-id3v2_version', '3',  # Use compatible ID3 tag version
                '-fflags', '+bitexact', # Ensure output consistency
                '-flags', '+bitexact',
                '-y',
                str(output_file)
            ]
            
            # Fix encoding issues
            result = subprocess.run(
                command, 
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=300,
                encoding='utf-8',
                errors='ignore'
            )
            
            if result.returncode == 0:
                # Verify output file
                if output_file.exists() and output_file.stat().st_size > 1024:
                    # Verify if converted file can be read normally
                    check_cmd = ['ffprobe', '-v', 'quiet', '-i', str(output_file)]
                    check_result = subprocess.run(check_cmd, capture_output=True)
                    
                    if check_result.returncode == 0:
                        print(f"   ✓ Conversion successful ({output_file.stat().st_size / 1024 / 1024:.2f} MB)")
                        success_count += 1
                    else:
                        raise Exception("Converted file cannot be read by ffprobe")
                else:
                    raise Exception("Output file creation failed")
            else:
                # Extract more detailed error information
                error_msg = result.stderr if result.stderr else "Unknown error"
                if "Invalid data found" in error_msg:
                    raise Exception("File contains invalid data, trying different parameters")
                else:
                    raise Exception(f"FFmpeg error: {error_msg}")
                
        except subprocess.TimeoutExpired:
            print(f"   ✗ Conversion timeout")
            failed_files.append(mp3_file.name)
        except Exception as e:
            print(f"   ✗ Conversion failed: {str(e)}")
            
            # Try alternative: use simpler parameters
            try:
                print("   Trying alternative conversion method...")
                simple_command = [
                    'ffmpeg', '-i', str(mp3_file),
                    '-map', '0:a',      # Only process audio stream
                    '-c:a', 'copy',     # Copy audio stream directly without re-encoding
                    '-y',
                    str(output_file.with_name(f"{mp3_file.stem}_simple_fixed.mp3"))
                ]
                
                simple_result = subprocess.run(
                    simple_command, 
                    capture_output=True,
                    timeout=300,
                    encoding='utf-8',
                    errors='ignore'
                )
                
                if simple_result.returncode == 0:
                    print("   ✓ Alternative method successful")
                    success_count += 1
                else:
                    failed_files.append(mp3_file.name)
                    
            except Exception as e2:
                print(f"   ✗ Alternative method also failed: {str(e2)}")
                failed_files.append(mp3_file.name)
    
    # Output summary
    print(f"\nConversion completed!")
    print(f"Successful: {success_count}/{len(mp3_files)}")
    if failed_files:
        print(f"Failed files: {', '.join(failed_files)}")
        print("\nFor failed files, recommended actions:")
        print("1. Try using other audio conversion tools")
        print("2. Check if original files are corrupted")
        print("3. Use online conversion tools as alternative")

if __name__ == "__main__":
    batch_convert_mp3_enhanced()
