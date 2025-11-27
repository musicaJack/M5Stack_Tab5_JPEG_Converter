import os
import subprocess
from pathlib import Path

def batch_convert_mp3_enhanced():
    """
    增强版批量转换，包含更多功能和错误处理
    """
    current_dir = Path.cwd()
    mp3_files = list(current_dir.glob("*.mp3"))
    
    # 排除已转换的文件（避免重复转换）
    mp3_files = [f for f in mp3_files if not f.name.endswith('_fixed.mp3')]
    
    if not mp3_files:
        print("当前目录下未找到需要转换的MP3文件")
        return
    
    print(f"找到 {len(mp3_files)} 个需要转换的MP3文件")
    
    success_count = 0
    failed_files = []
    
    for i, mp3_file in enumerate(mp3_files, 1):
        try:
            output_file = mp3_file.with_name(f"{mp3_file.stem}_fixed.mp3")
            
            print(f"[{i}/{len(mp3_files)}] 转换: {mp3_file.name}")
            
            # 使用FFmpeg进行转换
            command = [
                'ffmpeg', '-i', str(mp3_file),
                '-c:a', 'libmp3lame', '-b:a', '128k',
                '-ar', '44100', '-ac', '1', '-y',
                str(output_file)
            ]
            
            result = subprocess.run(
                command, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0:
                # 验证输出文件是否存在且大小合理
                if output_file.exists() and output_file.stat().st_size > 0:
                    print(f"   ✓ 成功 ({output_file.stat().st_size / 1024 / 1024:.2f} MB)")
                    success_count += 1
                else:
                    raise Exception("输出文件创建失败")
            else:
                raise Exception(f"FFmpeg错误: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print(f"   ✗ 超时")
            failed_files.append(mp3_file.name)
        except Exception as e:
            print(f"   ✗ 失败: {str(e)}")
            failed_files.append(mp3_file.name)
    
    # 输出总结
    print(f"\n转换完成！")
    print(f"成功: {success_count}/{len(mp3_files)}")
    if failed_files:
        print(f"失败的文件: {', '.join(failed_files)}")

if __name__ == "__main__":
    batch_convert_mp3_enhanced()