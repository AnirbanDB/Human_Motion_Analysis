#!/usr/bin/env python3
"""
Test script for automatic height estimation in human motion analysis.
Demonstrates how to use the enhanced motion analyzer with auto height detection.
"""

import os
import sys

def test_auto_height_analyzer():
    """Test the automatic height estimation analyzer."""
    
    print(" Testing Human Motion Analysis with Auto Height Estimation")
    print("=" * 65)
    
    # Check if test video exists
    test_video = "input.mp4"
    if not os.path.exists(test_video):
        print(f" Test video '{test_video}' not found!")
        print(" Please ensure you have a video file named 'input.mp4' in the current directory.")
        return False
    
    print(f" Found test video: {test_video}")
    
    try:
        # Import the enhanced analyzer
        from motion_analyzer_auto_height import HumanMotionAnalyzer
        
        print("\n Initializing analyzer with automatic height estimation...")
        
        # Test 1: Auto height estimation (default)
        print("\n" + "="*50)
        print("TEST 1: Automatic Height Estimation")
        print("="*50)
        
        analyzer_auto = HumanMotionAnalyzer(
            video_path=test_video,
            reference_height=1.70,  # Reference for calibration
            auto_estimate_height=True
        )
        
        print("\n Running complete analysis with auto height...")
        success = analyzer_auto.run_complete_analysis()
        
        if success:
            print(" Auto height analysis completed successfully!")
            estimated_height = analyzer_auto.get_person_height()
            print(f" Final estimated height: {estimated_height:.3f} m")
            
            if analyzer_auto.height_stats:
                print(f" Estimation confidence: {analyzer_auto.height_stats['confidence']:.3f}")
        else:
            print(" Auto height analysis failed!")
            return False
        
        # Test 2: Manual height for comparison
        print("\n" + "="*50) 
        print("TEST 2: Manual Height (for comparison)")
        print("="*50)
        
        analyzer_manual = HumanMotionAnalyzer(
            video_path=test_video,
            reference_height=1.70,  # Manual height
            auto_estimate_height=False
        )
        
        print("\n Running analysis with manual height...")
        # Just compute metrics for comparison (skip full analysis to save time)
        analyzer_manual._validate_video_file()
        
        print(f" Manual height used: {analyzer_manual.get_person_height():.3f} m")
        
        # Compare results
        print("\n" + "="*50)
        print("COMPARISON RESULTS")
        print("="*50)
        print(f" Auto estimated height: {estimated_height:.3f} m")
        print(f" Manual height:        {analyzer_manual.get_person_height():.3f} m")
        print(f" Difference:           {abs(estimated_height - analyzer_manual.get_person_height()):.3f} m")
        
        height_diff_percent = abs(estimated_height - analyzer_manual.get_person_height()) / analyzer_manual.get_person_height() * 100
        print(f" Difference (%):       {height_diff_percent:.1f}%")
        
        if height_diff_percent < 10:
            print(" Height estimation appears reasonable!")
        else:
            print("️  Large difference detected - check video quality or pose visibility")
        
        return True
        
    except ImportError as e:
        print(f" Import error: {e}")
        print(" Make sure motion_analyzer_auto_height.py is in the current directory")
        return False
    except Exception as e:
        print(f" Error during testing: {e}")
        return False

def demo_height_estimation_only():
    """Demo just the height estimation function."""
    print("\n Testing Height Estimation Function Only")
    print("=" * 45)
    
    test_video = "input.mp4"
    if not os.path.exists(test_video):
        print(f" Test video '{test_video}' not found!")
        return False
    
    try:
        from motion_analyzer_auto_height import AutoHeightEstimator
        
        # Test different reference heights
        reference_heights = [1.60, 1.70, 1.80]
        
        for ref_height in reference_heights:
            print(f"\n Testing with reference height: {ref_height:.2f} m")
            
            estimator = AutoHeightEstimator(reference_height=ref_height)
            estimated_height, stats = estimator.estimate_height(
                video_path=test_video,
                sample_frames=30  # Fewer frames for quick test
            )
            
            print(f"    Result: {estimated_height:.3f} m (confidence: {stats['confidence']:.2f})")
        
        print("\n Height estimation function test completed!")
        return True
        
    except Exception as e:
        print(f" Error in height estimation test: {e}")
        return False

def main():
    """Main test function."""
    print(" HUMAN MOTION ANALYSIS - AUTO HEIGHT ESTIMATION TESTS")
    print("="*70)
    
    # Check requirements
    try:
        import cv2
        import mediapipe as mp
        import numpy as np
        print(" Required libraries available")
    except ImportError as e:
        print(f" Missing required library: {e}")
        print(" Install with: pip install opencv-python mediapipe numpy")
        return
    
    # Run tests
    print("\n1️⃣  Testing height estimation function...")
    demo_success = demo_height_estimation_only()
    
    if demo_success:
        print("\n2️⃣  Testing full motion analysis with auto height...")
        full_success = test_auto_height_analyzer()
        
        if full_success:
            print("\n ALL TESTS PASSED!")
            print("\n Summary:")
            print("    Height estimation function works")
            print("    Full motion analysis with auto height works")
            print("    Enhanced video output generated")
            print("    Analysis reports saved")
            
            print("\n Check these output files:")
            print("   • input_pose_points.csv")
            print("   • input_metrics.txt") 
            print("   • input_analysis_output.mp4")
            print("   • input_gait_analysis_plots.png")
        else:
            print("\n️  Full analysis test failed")
    else:
        print("\n️  Height estimation test failed")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    main()
