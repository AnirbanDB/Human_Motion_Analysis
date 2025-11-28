#!/usr/bin/env python3
"""
Simple video viewer and frame extractor for motion analysis videos.
"""

import cv2
import os
import numpy as np
import matplotlib.pyplot as plt

def extract_sample_frames(video_path, num_samples=6):
    """Extract sample frames from the video for viewing."""
    print(f" Extracting sample frames from: {video_path}")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f" Could not open video: {video_path}")
        return
    
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    # Calculate frame indices to sample
    if frame_count < num_samples:
        frame_indices = list(range(frame_count))
    else:
        frame_indices = [int(i * frame_count / num_samples) for i in range(num_samples)]
    
    frames = []
    timestamps = []
    
    for idx in frame_indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if ret:
            # Convert BGR to RGB for matplotlib
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame_rgb)
            timestamps.append(idx / fps)
    
    cap.release()
    
    # Display frames
    if frames:
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        fig.suptitle(f'Sample Frames from {os.path.basename(video_path)}', fontsize=16, fontweight='bold')
        
        axes = axes.flatten() if len(frames) > 1 else [axes]
        
        for i, (frame, timestamp) in enumerate(zip(frames, timestamps)):
            if i < len(axes):
                axes[i].imshow(frame)
                axes[i].set_title(f'Frame {frame_indices[i]} (t={timestamp:.2f}s)')
                axes[i].axis('off')
        
        # Hide unused subplots
        for i in range(len(frames), len(axes)):
            axes[i].axis('off')
        
        plt.tight_layout()
        
        # Save the sample frames
        output_path = video_path.replace('.mp4', '_sample_frames.png')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.show()
        
        print(f" Sample frames saved to: {output_path}")
        return output_path
    
    return None

def play_video_frames(video_path, skip_frames=1):
    """Play video frames in a simple OpenCV window."""
    print(f"▶️  Playing video: {video_path}")
    print("   Press 'q' to quit, 'p' to pause, SPACE to step frame")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f" Could not open video: {video_path}")
        return
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    delay = int(1000 / fps)  # Delay in milliseconds
    
    paused = False
    frame_num = 0
    
    while True:
        if not paused:
            ret, frame = cap.read()
            if not ret:
                print(" End of video reached")
                break
            
            frame_num += 1
            
            # Skip frames if requested
            if frame_num % (skip_frames + 1) != 0:
                continue
        
        # Resize frame if too large
        height, width = frame.shape[:2]
        if width > 1200:
            scale = 1200 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            frame = cv2.resize(frame, (new_width, new_height))
        
        # Add frame info
        cv2.putText(frame, f"Frame: {frame_num}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Time: {frame_num/fps:.2f}s", (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to quit, 'p' to pause, SPACE to step", (10, height-20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow('Motion Analysis Video', frame)
        
        # Handle key presses
        key = cv2.waitKey(delay if not paused else 0) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('p'):
            paused = not paused
            print("️  Paused" if paused else "▶️  Playing")
        elif key == ord(' '):  # Space key
            paused = True
            ret, frame = cap.read()
            if ret:
                frame_num += 1
    
    cap.release()
    cv2.destroyAllWindows()

def create_gif_preview(video_path, output_gif=None, max_frames=30):
    """Create a GIF preview of the video."""
    if output_gif is None:
        output_gif = video_path.replace('.mp4', '_preview.gif')
    
    print(f"️  Creating GIF preview: {output_gif}")
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f" Could not open video: {video_path}")
        return None
    
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Sample frames for GIF
    step = max(1, frame_count // max_frames)
    frames = []
    
    for i in range(0, frame_count, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        if ret:
            # Resize for smaller GIF
            height, width = frame.shape[:2]
            if width > 400:
                scale = 400 / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame_rgb)
    
    cap.release()
    
    if frames:
        # Save as individual images (since we don't have PIL/imageio)
        print(f" Saving {len(frames)} frames as images...")
        for i, frame in enumerate(frames[:10]):  # Save first 10 frames
            frame_path = f"frame_{i:03d}.png"
            plt.figure(figsize=(8, 6))
            plt.imshow(frame)
            plt.title(f'Motion Analysis Frame {i+1}')
            plt.axis('off')
            plt.savefig(frame_path, dpi=100, bbox_inches='tight')
            plt.close()
        
        print(f" Saved 10 sample frames as frame_000.png to frame_009.png")
        return True
    
    return False

def main():
    """Main function."""
    print(" Video Viewer and Frame Extractor")
    print("=" * 50)
    
    # Check which videos exist
    videos_to_check = ["output_demo.mp4", "output_demo_compatible.mp4"]
    available_videos = [v for v in videos_to_check if os.path.exists(v)]
    
    if not available_videos:
        print(" No video files found!")
        return
    
    print(f" Available videos: {available_videos}")
    
    # Use the compatible version if available, otherwise the original
    video_path = "output_demo_compatible.mp4" if "output_demo_compatible.mp4" in available_videos else available_videos[0]
    
    print(f"\n Working with: {video_path}")
    
    # Extract sample frames
    print("\n1️⃣  Extracting sample frames...")
    sample_path = extract_sample_frames(video_path)
    
    # Create individual frame images
    print("\n2️⃣  Creating individual frame images...")
    create_gif_preview(video_path)
    
    print(f"\n3️⃣  To play the video interactively:")
    print(f"   Run: python -c \"import fix_video; fix_video.play_video_frames('{video_path}')\"")
    
    print(f"\n Files created:")
    if sample_path:
        print(f"    Sample frames: {sample_path}")
    print(f"    Individual frames: frame_000.png to frame_009.png")
    
    print(f"\n If videos still won't open, install VLC Media Player:")
    print(f"    https://www.videolan.org/vlc/")

if __name__ == "__main__":
    main()
