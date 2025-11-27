"""
Instagram Clip Creator - Pillow Only Version
Works with ONLY Pillow (no NumPy or OpenCV needed)
Uses FFmpeg or moviepy as fallback
"""

import subprocess
import sys
import os

# Check and install ONLY what we need
def ensure_package(package):
    try:
        __import__(package)
    except ImportError:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

print("Checking dependencies...")
ensure_package("PIL")

try:
    # Try moviepy first (pure Python, easier)
    ensure_package("moviepy")
    USE_MOVIEPY = True
    print("✅ Using moviepy for video processing")
except:
    USE_MOVIEPY = False
    print("⚠️ moviepy not available, will use FFmpeg if installed")

from pathlib import Path
from datetime import datetime
import random

if USE_MOVIEPY:
    from moviepy.editor import VideoFileClip
    from moviepy.video.fx import crop, resize

class SimpleClipCreator:
    def __init__(self, source_folder="source_videos", output_folder="output_clips"):
        self.source_folder = Path(source_folder)
        self.output_folder = Path(output_folder)
        self.output_folder.mkdir(exist_ok=True)
        self.source_folder.mkdir(exist_ok=True)
        
        self.strategies = [
            {"name": "viral_moment", "duration": (10, 30)},
            {"name": "funny_clip", "duration": (8, 25)},
            {"name": "best_scene", "duration": (15, 40)}
        ]
    
    def check_ffmpeg(self):
        """Check if FFmpeg is available"""
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         stdout=subprocess.PIPE, 
                         stderr=subprocess.PIPE,
                         timeout=5)
            return True
        except:
            return False
    
    def create_with_moviepy(self, video_path, start, duration, output_path):
        """Create clip using moviepy"""
        print(f"  Using moviepy...")
        
        clip = VideoFileClip(str(video_path))
        
        # Extract segment
        segment = clip.subclip(start, start + duration)
        
        # Convert to vertical (9:16)
        w, h = segment.size
        target_aspect = 9/16
        
        if w/h > target_aspect:
            new_w = int(h * target_aspect)
            segment = crop(segment, x_center=w/2, width=new_w)
        else:
            new_h = int(w / target_aspect)
            segment = crop(segment, y_center=h/2, height=new_h)
        
        # Resize to Instagram size
        segment = resize(segment, height=1920)
        
        # Write output
        segment.write_videofile(
            str(output_path),
            fps=30,
            codec='libx264',
            audio_codec='aac'
        )
        
        clip.close()
        segment.close()
    
    def create_with_ffmpeg(self, video_path, start, duration, output_path):
        """Create clip using FFmpeg"""
        print(f"  Using FFmpeg...")
        
        cmd = [
            'ffmpeg', '-y',
            '-ss', str(start),
            '-i', str(video_path),
            '-t', str(duration),
            '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920',
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '23',
            '-c:a', 'aac',
            '-r', '30',
            str(output_path)
        ]
        
        subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    def create_clip(self, video_path, start, duration):
        """Create a single clip"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_name = f"clip_{timestamp}.mp4"
        output_path = self.output_folder / output_name
        
        print(f"\n📹 Creating clip from {video_path.name}")
        print(f"   Start: {start:.1f}s, Duration: {duration:.1f}s")
        
        try:
            if USE_MOVIEPY:
                self.create_with_moviepy(video_path, start, duration, output_path)
            elif self.check_ffmpeg():
                self.create_with_ffmpeg(video_path, start, duration, output_path)
            else:
                print("❌ No video processor available!")
                print("   Install either moviepy or FFmpeg")
                return None
            
            print(f"✅ Saved: {output_name}")
            return output_path
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def batch_create(self, num_clips=6):
        """Create multiple clips"""
        print("\n" + "="*50)
        print("🎬 Starting Clip Creation")
        print("="*50 + "\n")
        
        video_files = list(self.source_folder.glob("*.mp4")) + \
                     list(self.source_folder.glob("*.mkv")) + \
                     list(self.source_folder.glob("*.avi"))
        
        if not video_files:
            print(f"❌ No videos in {self.source_folder}")
            return []
        
        print(f"📂 Found {len(video_files)} video(s)")
        
        created = []
        for i in range(num_clips):
            if not video_files:
                break
            
            video = random.choice(video_files)
            strategy = random.choice(self.strategies)
            
            # Random start time (avoid first/last 10 seconds)
            # Assume videos are at least 2 minutes long
            start = random.uniform(10, 60)
            duration = random.uniform(*strategy["duration"])
            
            clip_path = self.create_clip(video, start, duration)
            
            if clip_path:
                created.append(clip_path)
            
            if i < num_clips - 1:
                print(f"\n{'='*50}")
        
        print("\n" + "="*50)
        print(f"🎉 Created {len(created)} clips!")
        print(f"📁 Location: {self.output_folder}")
        print("="*50)
        
        return created

# Run
if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════╗
    ║  Simple Instagram Clip Creator       ║
    ║  Works with minimal dependencies     ║
    ╚═══════════════════════════════════════╝
    """)
    
    creator = SimpleClipCreator()
    
    print("\n📋 Setup:")
    print(f"  1. Add videos to: {creator.source_folder}")
    print(f"  2. Clips will be in: {creator.output_folder}\n")
    
    if not list(creator.source_folder.glob("*.mp4")):
        print("⚠️ No videos found! Add some videos first.")
        creator.source_folder.mkdir(exist_ok=True)
        print(f"✅ Created {creator.source_folder} folder")
        print("   Add your videos and run again!")
    else:
        clips = creator.batch_create(num_clips=6)
        
        if clips:
            print("\n💡 Next steps:")
            print("  1. Open output_clips folder")
            print("  2. Upload clips to Instagram")
            print("  3. Make money! 💰")