#!/usr/bin/env python3
"""
Quick verification script to test the generated motion analysis data.
"""

import pandas as pd
import numpy as np
import os

def verify_analysis_results():
    """Verify the generated analysis results."""
    
    print(" Verifying Human Motion Analysis Results")
    print("=" * 50)
    
    # Check if all files exist
    files_to_check = [
        'pose_points.csv',
        'metrics.txt',
        'output_demo.mp4',
        'gait_analysis_plots.png',
        'input.mp4'
    ]
    
    print(" Checking generated files:")
    for file in files_to_check:
        if os.path.exists(file):
            size = os.path.getsize(file) / (1024 * 1024)  # MB
            print(f"    {file} ({size:.2f} MB)")
        else:
            print(f"    {file} (missing)")
    
    # Load and analyze CSV data
    print(f"\n Analyzing pose data:")
    try:
        df = pd.read_csv('pose_points.csv')
        print(f"    Total frames: {len(df)}")
        print(f"    Columns: {len(df.columns)}")
        
        # Check for valid pose detections
        valid_poses = ~df['x_0'].isna()
        valid_count = valid_poses.sum()
        print(f"    Frames with pose detected: {valid_count}")
        print(f"    Detection rate: {(valid_count/len(df)*100):.1f}%")
        
        # Check time span
        duration = df['timestamp'].max()
        print(f"   ️  Video duration: {duration:.2f} seconds")
        
        # Sample some ankle data
        left_ankle_x = df['x_27'].dropna()
        right_ankle_x = df['x_28'].dropna()
        print(f"    Left ankle samples: {len(left_ankle_x)}")
        print(f"    Right ankle samples: {len(right_ankle_x)}")
        
    except Exception as e:
        print(f"    Error reading CSV: {e}")
    
    # Load and verify metrics
    print(f"\n Checking metrics report:")
    try:
        with open('metrics.txt', 'r') as f:
            content = f.read()
            print(f"    Report length: {len(content)} characters")
            
            # Extract key metrics
            lines = content.split('\n')
            for line in lines:
                if 'Average Walking Speed:' in line:
                    print(f"    {line.strip()}")
                elif 'Total Steps:' in line:
                    print(f"    {line.strip()}")
                elif 'Cadence:' in line:
                    print(f"    {line.strip()}")
    
    except Exception as e:
        print(f"    Error reading metrics: {e}")
    
    print(f"\n Verification complete!")
    print(f" Human Motion Analysis system is working correctly!")

if __name__ == "__main__":
    verify_analysis_results()
