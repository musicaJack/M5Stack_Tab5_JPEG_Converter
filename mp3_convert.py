import os
import subprocess
from pathlib import Path

def batch_convert_mp3_enhanced():
    """
    Enhanced batch conversion with more features and error handling
    """
    current_dir = Path.cwd()
    mp3_files = list(current_dir.glob("*.mp3"))
    
    # Exclude already converted files (avoid duplicate conversion)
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
            
            # Use FFmpeg for conversion
            command = [
                'ffmpeg', '-i', str(mp3_file),
                '-c:a', 'libmp3lame', '-b:a', '128k',  # MP3 codec with 128k bitrate
                '-ar', '44100', '-ac', '1', '-y',      # 44.1kHz sample rate, mono
                str(output_file)
            ]
            
            result = subprocess.run(
                command, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5-minute timeout
            )
            
            if result.returncode == 0:
                # Verify output file exists and has reasonable size
                if output_file.exists() and output_file.stat().st_size > 0:
                    print(f"   ✓ Success ({output_file.stat().st_size / 1024 / 1024:.2f} MB)")
                    success_count += 1
                else:
                    raise Exception("Output file creation failed")
            else:
                raise Exception(f"FFmpeg error: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print(f"   ✗ Timeout")
            failed_files.append(mp3_file.name)
        except Exception as e:
            print(f"   ✗ Failed: {str(e)}")
            failed_files.append(mp3_file.name)
    
    # Print summary
    print(f"\nConversion completed!")
    print(f"Successful: {success_count}/{len(mp3_files)}")
    if failed_files:
        print(f"Failed files: {', '.join(failed_files)}")

if __name__ == "__main__":
    batch_convert_mp3_enhanced()
