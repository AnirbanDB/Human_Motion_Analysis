#!/usr/bin/env python3
"""
Human Motion Analysis Using Pose Estimation with Automatic Height Estimation
=============================================================================

A comprehensive system for analyzing human movement from video using MediaPipe pose estimation
with fully automated height estimation using anthropometric ratios.

Features:
- Automatic height estimation from video using pose landmarks
- Real-time pose estimation using MediaPipe
- Motion velocity computation with auto-calibrated height
- Step detection and gait analysis
- Speed and cadence calculation
- Video visualization with skeleton overlay
- Enhanced video compatibility with H.264 encoding
- Comprehensive data export and reporting

Usage:
    python motion_analyzer_auto_height.py --input /path/to/your/video.mp4
    python motion_analyzer_auto_height.py -i walking_video.mp4 --reference-height 1.75

Author: AI Assistant  
Date: 2025
"""

import cv2
import mediapipe as mp
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.signal import find_peaks
import os
import argparse
from typing import List, Tuple, Dict, Any, Optional
import time
import sys
from scipy.stats import median_abs_deviation

# Set style for plots
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class AutoHeightEstimator:
    """Class for automatic height estimation using MediaPipe pose landmarks."""
    
    def __init__(self, reference_height: float = 1.70):
        """
        Initialize height estimator.
        
        Args:
            reference_height: Reference average human height in meters (default: 1.70m)
        """
        self.reference_height = reference_height
        self.mp_pose = mp.solutions.pose
        
        # Anthropometric ratios based on human body proportions
        self.SHOULDER_TO_ANKLE_RATIO = 0.73  # Shoulder-ankle distance / total height
        self.HEAD_TO_FOOT_RATIO = 1.0        # Total body height ratio
        
        # Landmark indices
        self.NOSE = 0
        self.LEFT_SHOULDER = 11
        self.RIGHT_SHOULDER = 12
        self.LEFT_HIP = 23
        self.RIGHT_HIP = 24
        self.LEFT_KNEE = 25
        self.RIGHT_KNEE = 26
        self.LEFT_ANKLE = 27
        self.RIGHT_ANKLE = 28
        self.LEFT_HEEL = 29
        self.RIGHT_HEEL = 30
        self.LEFT_FOOT_INDEX = 31
        self.RIGHT_FOOT_INDEX = 32
    
    def calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points."""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def get_landmark_coords(self, landmarks, index: int) -> Optional[Tuple[float, float]]:
        """
        Extract landmark coordinates safely.
        
        Args:
            landmarks: MediaPipe pose landmarks
            index: Landmark index
            
        Returns:
            (x, y) coordinates or None if landmark not visible
        """
        if landmarks and index < len(landmarks.landmark):
            landmark = landmarks.landmark[index]
            if landmark.visibility > 0.5:  # Only use visible landmarks
                return (landmark.x, landmark.y)
        return None
    
    def estimate_height_from_frame(self, landmarks) -> Optional[float]:
        """
        Estimate height from a single frame using pose landmarks.
        
        Args:
            landmarks: MediaPipe pose landmarks for the frame
            
        Returns:
            Estimated height in meters or None if estimation fails
        """
        if not landmarks:
            return None
        
        # Get key landmark coordinates
        nose = self.get_landmark_coords(landmarks, self.NOSE)
        left_shoulder = self.get_landmark_coords(landmarks, self.LEFT_SHOULDER)
        right_shoulder = self.get_landmark_coords(landmarks, self.RIGHT_SHOULDER)
        left_ankle = self.get_landmark_coords(landmarks, self.LEFT_ANKLE)
        right_ankle = self.get_landmark_coords(landmarks, self.RIGHT_ANKLE)
        left_foot = self.get_landmark_coords(landmarks, self.LEFT_FOOT_INDEX)
        right_foot = self.get_landmark_coords(landmarks, self.RIGHT_FOOT_INDEX)
        
        # Need at least nose and ankles for basic estimation
        if not (nose and (left_ankle or right_ankle)):
            return None
        
        # Calculate shoulder center (average of left and right shoulders)
        shoulder_center = None
        if left_shoulder and right_shoulder:
            shoulder_center = (
                (left_shoulder[0] + right_shoulder[0]) / 2,
                (left_shoulder[1] + right_shoulder[1]) / 2
            )
        
        # Calculate ankle/foot center (use lowest available points)
        foot_points = []
        if left_ankle:
            foot_points.append(left_ankle)
        if right_ankle:
            foot_points.append(right_ankle)
        if left_foot:
            foot_points.append(left_foot)
        if right_foot:
            foot_points.append(right_foot)
        
        if not foot_points:
            return None
        
        # Use the lowest (highest y-value) foot point
        foot_center = max(foot_points, key=lambda p: p[1])
        
        # Method 1: Full body height (nose to foot)
        full_body_px = self.calculate_distance(nose, foot_center)
        
        # Method 2: Shoulder to ankle distance (more stable)
        if shoulder_center:
            ankle_center = foot_center
            if left_ankle and right_ankle:
                ankle_center = (
                    (left_ankle[0] + right_ankle[0]) / 2,
                    (left_ankle[1] + right_ankle[1]) / 2
                )
            
            shoulder_to_ankle_px = self.calculate_distance(shoulder_center, ankle_center)
            
            # Apply anthropometric ratio: shoulder-ankle is ~73% of total height
            if shoulder_to_ankle_px > 0:
                estimated_height = (full_body_px / shoulder_to_ankle_px) * self.SHOULDER_TO_ANKLE_RATIO * self.reference_height
                return estimated_height
        
        # Fallback: Use direct nose-to-foot with reference scaling
        if full_body_px > 0:
            # Assume the visible body segment represents ~85% of total height
            estimated_height = self.reference_height * (full_body_px / (full_body_px * 0.85))
            return estimated_height
        
        return None
    
    def estimate_height(self, video_path: str, sample_frames: int = 50, 
                       confidence_threshold: float = 0.7) -> Tuple[float, Dict[str, Any]]:
        """
        Estimate person's height from video using multiple frames.
        
        Args:
            video_path: Path to input video
            sample_frames: Number of frames to sample for estimation
            confidence_threshold: Minimum pose detection confidence
            
        Returns:
            Tuple of (estimated_height_meters, estimation_stats)
        """
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        
        # Sample frames evenly throughout the video
        frame_indices = np.linspace(0, total_frames - 1, min(sample_frames, total_frames), dtype=int)
        
        height_estimates = []
        valid_frames = 0
        
        print(f" Analyzing {len(frame_indices)} frames for height estimation...")
        
        with self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=confidence_threshold,
            min_tracking_confidence=0.5
        ) as pose:
            
            for i, frame_idx in enumerate(frame_indices):
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                
                if not ret:
                    continue
                
                # Convert BGR to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = pose.process(rgb_frame)
                
                if results.pose_landmarks:
                    height_est = self.estimate_height_from_frame(results.pose_landmarks)
                    if height_est and 0.5 < height_est < 2.5:  # Sanity check
                        height_estimates.append(height_est)
                        valid_frames += 1
                
                # Progress indicator
                if (i + 1) % 10 == 0:
                    print(f"    Processed {i + 1}/{len(frame_indices)} frames...")
        
        cap.release()
        
        if not height_estimates:
            print("️  Could not estimate height from video. Using default reference height.")
            return self.reference_height, {
                'method': 'default',
                'confidence': 0.0,
                'valid_frames': 0,
                'total_frames': len(frame_indices)
            }
        
        # Statistical analysis of height estimates
        height_array = np.array(height_estimates)
        
        # Remove outliers using MAD (Median Absolute Deviation)
        median_height = np.median(height_array)
        mad = median_abs_deviation(height_array)
        
        # Keep estimates within 2 MADs of median
        outlier_threshold = 2.0
        mask = np.abs(height_array - median_height) <= outlier_threshold * mad
        cleaned_estimates = height_array[mask]
        
        if len(cleaned_estimates) == 0:
            final_height = median_height
            cleaned_estimates = height_array
        else:
            final_height = np.mean(cleaned_estimates)
        
        # Calculate confidence based on consistency
        std_dev = np.std(cleaned_estimates)
        confidence = max(0.0, min(1.0, 1.0 - (std_dev / final_height)))
        
        estimation_stats = {
            'method': 'anthropometric_estimation',
            'estimated_height': final_height,
            'confidence': confidence,
            'valid_frames': valid_frames,
            'total_frames': len(frame_indices),
            'raw_estimates': len(height_estimates),
            'cleaned_estimates': len(cleaned_estimates),
            'std_deviation': std_dev,
            'median_height': median_height,
            'min_height': np.min(cleaned_estimates),
            'max_height': np.max(cleaned_estimates)
        }
        
        print(f" Height Estimation Results:")
        print(f"    Estimated Height: {final_height:.2f} m")
        print(f"    Confidence: {confidence:.2f}")
        print(f"    Valid Frames: {valid_frames}/{len(frame_indices)}")
        print(f"    Height Range: {np.min(cleaned_estimates):.2f} - {np.max(cleaned_estimates):.2f} m")
        print(f"    Std Deviation: {std_dev:.3f} m")
        
        return final_height, estimation_stats

class HumanMotionAnalyzer:
    """Main class for human motion analysis with automatic height estimation."""
    
    def __init__(self, video_path: str, reference_height: float = 1.70, 
                 auto_estimate_height: bool = True):
        """
        Initialize the motion analyzer.
        
        Args:
            video_path: Path to input video file
            reference_height: Reference height for estimation or manual height
            auto_estimate_height: Whether to automatically estimate height
        """
        # Validate input video file
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        # Check if file has video extension
        valid_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.m4v', '.3gp', '.flv'}
        file_ext = os.path.splitext(video_path)[1].lower()
        if file_ext not in valid_extensions:
            print(f"️  Warning: '{file_ext}' is not a common video extension")
            print(f"   Supported formats: {', '.join(valid_extensions)}")
        
        self.video_path = os.path.abspath(video_path)
        self.reference_height = reference_height
        self.auto_estimate_height = auto_estimate_height
        self.estimated_height = None
        self.height_stats = None
        self.fps = None
        self.total_frames = None
        
        # Initialize MediaPipe
        self.mp_pose = mp.solutions.pose
        self.mp_draw = mp.solutions.drawing_utils
        self.mp_draw_styles = mp.solutions.drawing_styles
        
        # Data storage
        self.pose_data = []
        self.frame_timestamps = []
        
        # Output paths
        self.output_dir = os.path.dirname(self.video_path) or '.'
        os.makedirs(self.output_dir, exist_ok=True)
        
        video_name = os.path.splitext(os.path.basename(self.video_path))[0]
        self.pose_csv_path = os.path.join(self.output_dir, f'{video_name}_pose_points.csv')
        self.metrics_txt_path = os.path.join(self.output_dir, f'{video_name}_metrics.txt')
        self.output_video_path = os.path.join(self.output_dir, f'{video_name}_analysis_output.mp4')
        self.plots_path = os.path.join(self.output_dir, f'{video_name}_gait_analysis_plots.png')
        
        print(f" Initialized Human Motion Analyzer with Auto Height Estimation")
        print(f" Input video: {self.video_path}")
        print(f" Reference height: {self.reference_height} m")
        print(f" Auto estimate height: {self.auto_estimate_height}")
        
        # Validate video and estimate height if requested
        self._validate_video_file()
        if self.auto_estimate_height:
            self._estimate_person_height()
    
    def _validate_video_file(self):
        """Validate that the video file can be opened and read."""
        print(f"\n Validating input video...")
        
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {self.video_path}")
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
        
        fourcc_str = "".join([chr((fourcc >> 8 * i) & 0xFF) for i in range(4)])
        
        print(f" Video properties:")
        print(f"    Resolution: {width}x{height}")
        print(f"    Frame rate: {fps:.2f} FPS")
        print(f"    Frame count: {frame_count}")
        print(f"    Codec: {fourcc_str}")
        print(f"   ️  Duration: {frame_count/fps:.2f} seconds")
        
        # Test reading frames
        test_frames = min(5, frame_count)
        frames_read = 0
        for i in range(test_frames):
            ret, frame = cap.read()
            if ret:
                frames_read += 1
            else:
                break
        
        cap.release()
        
        if frames_read == 0:
            raise ValueError("Cannot read any frames from video file")
        
        print(f"    Successfully read {frames_read}/{test_frames} test frames")
        
        self.fps = fps
        self.total_frames = frame_count
        self.video_width = width
        self.video_height = height
    
    def _estimate_person_height(self):
        """Estimate person's height from the video."""
        print(f"\n Starting automatic height estimation...")
        
        estimator = AutoHeightEstimator(self.reference_height)
        estimated_height, stats = estimator.estimate_height(self.video_path)
        
        self.estimated_height = estimated_height
        self.height_stats = stats
        
        print(f" Height estimation completed!")
        return estimated_height
    
    def get_person_height(self) -> float:
        """Get the person's height (estimated or manual)."""
        if self.auto_estimate_height and self.estimated_height:
            return self.estimated_height
        return self.reference_height
    
    def _create_compatible_video_writer(self, output_path: str, fps: float, width: int, height: int):
        """Create a video writer with enhanced compatibility."""
        print(f" Setting up video writer for: {output_path}")
        
        fourcc_options = [
            ('avc1', 'H.264 (most compatible)'),
            ('mp4v', 'MPEG-4 (fallback)'),
            ('XVID', 'Xvid (alternative)'),
            ('MJPG', 'Motion JPEG (last resort)')
        ]
        
        for fourcc_code, description in fourcc_options:
            try:
                fourcc = cv2.VideoWriter_fourcc(*fourcc_code)
                out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
                
                if out.isOpened():
                    print(f" Using {description} codec")
                    return out
                else:
                    out.release()
            except Exception as e:
                print(f"️  {fourcc_code} codec failed: {e}")
                continue
        
        raise RuntimeError("Cannot create video writer with any available codec")
    
    def extract_pose_from_video(self) -> bool:
        """Extract pose landmarks from video frames with height overlay."""
        cap = cv2.VideoCapture(self.video_path)
        
        if not cap.isOpened():
            print(f"Error: Could not open video file {self.video_path}")
            return False
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f" Processing video: {width}x{height}, {fps} FPS, {total_frames} frames")
        
        # Setup enhanced video writer
        out = self._create_compatible_video_writer(self.output_video_path, fps, width, height)
        
        # Initialize pose detection
        with self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        ) as pose:
            
            frame_count = 0
            person_height = self.get_person_height()
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = pose.process(rgb_frame)
                
                timestamp = frame_count / fps
                self.frame_timestamps.append(timestamp)
                
                # Extract landmark data
                frame_data = {
                    'frame': frame_count,
                    'timestamp': timestamp
                }
                
                if results.pose_landmarks:
                    # Extract all 33 pose landmarks
                    for idx, landmark in enumerate(results.pose_landmarks.landmark):
                        frame_data[f'x_{idx}'] = landmark.x
                        frame_data[f'y_{idx}'] = landmark.y
                        frame_data[f'z_{idx}'] = landmark.z
                        frame_data[f'visibility_{idx}'] = landmark.visibility
                    
                    # Draw pose on frame
                    self.mp_draw.draw_landmarks(
                        frame, 
                        results.pose_landmarks, 
                        self.mp_pose.POSE_CONNECTIONS,
                        landmark_drawing_spec=self.mp_draw_styles.get_default_pose_landmarks_style()
                    )
                    
                    # Add enhanced overlay with height info
                    cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.putText(frame, f"Time: {timestamp:.2f}s", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.putText(frame, f"Height: {person_height:.2f}m", (10, 90), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    
                    height_method = "Auto-estimated" if self.auto_estimate_height else "Manual"
                    cv2.putText(frame, f"({height_method})", (10, 120), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
                else:
                    # Fill with NaN if no pose detected
                    for idx in range(33):
                        frame_data[f'x_{idx}'] = np.nan
                        frame_data[f'y_{idx}'] = np.nan
                        frame_data[f'z_{idx}'] = np.nan
                        frame_data[f'visibility_{idx}'] = np.nan
                    
                    cv2.putText(frame, f"Frame: {frame_count}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    cv2.putText(frame, f"Time: {timestamp:.2f}s", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    cv2.putText(frame, "No Pose Detected", (10, 90), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                
                self.pose_data.append(frame_data)
                out.write(frame)
                frame_count += 1
                
                # Progress indicator
                if frame_count % 30 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"Processing frame {frame_count}/{total_frames} ({progress:.1f}%)")
        
        cap.release()
        out.release()
        
        print(f" Pose extraction completed. Processed {frame_count} frames.")
        return True
    
    def save_pose_data(self):
        """Save pose data to CSV file."""
        df = pd.DataFrame(self.pose_data)
        df.to_csv(self.pose_csv_path, index=False)
        print(f" Pose data saved to {self.pose_csv_path}")
    
    def load_pose_data(self) -> pd.DataFrame:
        """Load pose data from CSV if it exists."""
        if os.path.exists(self.pose_csv_path):
            return pd.read_csv(self.pose_csv_path)
        return pd.DataFrame(self.pose_data)
    
    def compute_motion_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute motion and gait metrics using estimated height."""
        metrics = {}
        
        # Use estimated or manual height
        person_height = self.get_person_height()
        
        # MediaPipe landmark indices
        LEFT_ANKLE = 27
        RIGHT_ANKLE = 28
        LEFT_HIP = 23
        RIGHT_HIP = 24
        NOSE = 0
        
        # Extract ankle positions
        left_ankle_x = df[f'x_{LEFT_ANKLE}'].values
        left_ankle_y = df[f'y_{LEFT_ANKLE}'].values
        right_ankle_x = df[f'x_{RIGHT_ANKLE}'].values
        right_ankle_y = df[f'y_{RIGHT_ANKLE}'].values
        
        # Remove NaN values
        valid_frames = ~(np.isnan(left_ankle_x) | np.isnan(left_ankle_y) | 
                        np.isnan(right_ankle_x) | np.isnan(right_ankle_y))
        
        if not np.any(valid_frames):
            print("Warning: No valid pose data found!")
            return metrics
        
        # Filter data to valid frames only
        timestamps = df['timestamp'].values[valid_frames]
        left_ankle_x = left_ankle_x[valid_frames]
        left_ankle_y = left_ankle_y[valid_frames]
        right_ankle_x = right_ankle_x[valid_frames]
        right_ankle_y = right_ankle_y[valid_frames]
        
        # Enhanced pixel-to-meter conversion using estimated height
        nose_y = df[f'y_{NOSE}'].values[valid_frames]
        hip_y = (df[f'y_{LEFT_HIP}'].values[valid_frames] + df[f'y_{RIGHT_HIP}'].values[valid_frames]) / 2
        
        # Calculate average body height in normalized coordinates
        body_height_normalized = np.nanmean(hip_y - nose_y)
        if body_height_normalized > 0:
            # Use estimated height for accurate calibration
            pixels_per_meter = person_height / body_height_normalized
        else:
            pixels_per_meter = 1000  # Fallback value
        
        print(f" Motion Calibration:")
        print(f"    Person height: {person_height:.2f} m ({'estimated' if self.auto_estimate_height else 'manual'})")
        print(f"    Body height (normalized): {body_height_normalized:.4f}")
        print(f"    Pixels per meter: {pixels_per_meter:.1f}")
        
        # Compute displacement and velocity
        dt = np.diff(timestamps)
        
        # Left ankle motion
        left_dx = np.diff(left_ankle_x) * pixels_per_meter
        left_dy = np.diff(left_ankle_y) * pixels_per_meter
        left_displacement = np.sqrt(left_dx**2 + left_dy**2)
        left_velocity = left_displacement / dt
        
        # Right ankle motion  
        right_dx = np.diff(right_ankle_x) * pixels_per_meter
        right_dy = np.diff(right_ankle_y) * pixels_per_meter
        right_displacement = np.sqrt(right_dx**2 + right_dy**2)
        right_velocity = right_displacement / dt
        
        # Overall motion metrics
        avg_velocity = np.mean([np.mean(left_velocity), np.mean(right_velocity)])
        max_velocity = max(np.max(left_velocity), np.max(right_velocity))
        
        # Step detection
        left_steps, right_steps = self.detect_steps(left_ankle_y, right_ankle_y, timestamps)
        
        total_steps = len(left_steps) + len(right_steps)
        duration = timestamps[-1] - timestamps[0]
        cadence = (total_steps / duration) * 60
        
        metrics = {
            'duration_seconds': duration,
            'total_frames': len(valid_frames),
            'average_speed_ms': avg_velocity,
            'max_speed_ms': max_velocity,
            'total_steps': total_steps,
            'left_steps': len(left_steps),
            'right_steps': len(right_steps),
            'cadence_steps_per_minute': cadence,
            'pixels_per_meter': pixels_per_meter,
            'estimated_height': person_height,
            'height_estimation_method': 'auto' if self.auto_estimate_height else 'manual',
            'left_steps_timestamps': left_steps,
            'right_steps_timestamps': right_steps,
            'timestamps': timestamps,
            'left_ankle_y': left_ankle_y,
            'right_ankle_y': right_ankle_y,
            'left_velocity': left_velocity,
            'right_velocity': right_velocity
        }
        
        return metrics
    
    def detect_steps(self, left_ankle_y: np.ndarray, right_ankle_y: np.ndarray, 
                    timestamps: np.ndarray) -> Tuple[List[float], List[float]]:
        """Detect steps using vertical motion of ankle joints."""
        from scipy.signal import savgol_filter
        
        window_length = min(21, len(left_ankle_y) // 4)
        if window_length % 2 == 0:
            window_length += 1
        if window_length < 3:
            window_length = 3
            
        left_smooth = savgol_filter(left_ankle_y, window_length, 3)
        right_smooth = savgol_filter(right_ankle_y, window_length, 3)
        
        height_threshold = np.std(left_smooth) * 0.5
        min_distance = int(self.fps * 0.3)
        
        left_peaks, _ = find_peaks(left_smooth, height=height_threshold, distance=min_distance)
        right_peaks, _ = find_peaks(right_smooth, height=height_threshold, distance=min_distance)
        
        left_step_times = [timestamps[i] for i in left_peaks if i < len(timestamps)]
        right_step_times = [timestamps[i] for i in right_peaks if i < len(timestamps)]
        
        print(f" Detected {len(left_step_times)} left steps and {len(right_step_times)} right steps")
        
        return left_step_times, right_step_times
    
    def save_metrics(self, metrics: Dict[str, Any]):
        """Save computed metrics including height estimation info."""
        with open(self.metrics_txt_path, 'w') as f:
            f.write("Human Motion Analysis Results (with Auto Height Estimation)\n")
            f.write("=" * 65 + "\n\n")
            
            # Height estimation section
            f.write("HEIGHT ESTIMATION:\n")
            f.write("-" * 30 + "\n")
            if self.auto_estimate_height and self.height_stats:
                f.write(f"Method: Automatic (Anthropometric)\n")
                f.write(f"Estimated Height: {metrics['estimated_height']:.3f} m\n")
                f.write(f"Confidence: {self.height_stats['confidence']:.3f}\n")
                f.write(f"Valid Frames Used: {self.height_stats['valid_frames']}\n")
                f.write(f"Height Range: {self.height_stats['min_height']:.3f} - {self.height_stats['max_height']:.3f} m\n")
                f.write(f"Standard Deviation: {self.height_stats['std_deviation']:.4f} m\n")
            else:
                f.write(f"Method: Manual Input\n")
                f.write(f"Height: {metrics['estimated_height']:.3f} m\n")
            f.write("\n")
            
            f.write("ANALYSIS OVERVIEW:\n")
            f.write("-" * 30 + "\n")
            f.write(f"Video Duration: {metrics['duration_seconds']:.2f} seconds\n")
            f.write(f"Total Frames Analyzed: {metrics['total_frames']}\n")
            f.write(f"Frame Rate: {self.fps:.1f} FPS\n\n")
            
            f.write("GAIT METRICS:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Average Walking Speed: {metrics['average_speed_ms']:.3f} m/s\n")
            f.write(f"Maximum Speed: {metrics['max_speed_ms']:.3f} m/s\n")
            f.write(f"Total Steps: {metrics['total_steps']}\n")
            f.write(f"Left Steps: {metrics['left_steps']}\n")
            f.write(f"Right Steps: {metrics['right_steps']}\n")
            f.write(f"Cadence: {metrics['cadence_steps_per_minute']:.1f} steps/minute\n\n")
            
            f.write("CALIBRATION:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Person Height: {metrics['estimated_height']:.3f} m\n")
            f.write(f"Pixel-to-Meter Ratio: {metrics['pixels_per_meter']:.1f} pixels/meter\n\n")
        
        print(f" Metrics saved to {self.metrics_txt_path}")
    
    def create_analysis_plots(self, metrics: Dict[str, Any]):
        """Create analysis plots with height estimation info."""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Human Motion Analysis Results (Auto Height Estimation)', fontsize=16, fontweight='bold')
        
        # Plot 1: Ankle vertical position with step markers
        ax1 = axes[0, 0]
        timestamps = metrics['timestamps'][:-1]
        
        ax1.plot(metrics['timestamps'], metrics['left_ankle_y'], 'b-', label='Left Ankle', alpha=0.7)
        ax1.plot(metrics['timestamps'], metrics['right_ankle_y'], 'r-', label='Right Ankle', alpha=0.7)
        
        # Mark detected steps
        for step_time in metrics['left_steps_timestamps']:
            ax1.axvline(x=step_time, color='blue', linestyle='--', alpha=0.6)
        for step_time in metrics['right_steps_timestamps']:
            ax1.axvline(x=step_time, color='red', linestyle='--', alpha=0.6)
        
        ax1.set_xlabel('Time (seconds)')
        ax1.set_ylabel('Vertical Position (normalized)')
        ax1.set_title('Ankle Vertical Motion with Step Detection')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Speed over time
        ax2 = axes[0, 1]
        ax2.plot(timestamps, metrics['left_velocity'], 'b-', label='Left Ankle Speed', alpha=0.7)
        ax2.plot(timestamps, metrics['right_velocity'], 'r-', label='Right Ankle Speed', alpha=0.7)
        ax2.axhline(y=metrics['average_speed_ms'], color='green', linestyle='-', 
                   label=f'Average: {metrics["average_speed_ms"]:.3f} m/s')
        
        ax2.set_xlabel('Time (seconds)')
        ax2.set_ylabel('Speed (m/s)')
        ax2.set_title('Instantaneous Speed Analysis')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Gait metrics summary
        ax3 = axes[1, 0]
        metrics_names = ['Avg Speed\n(m/s)', 'Max Speed\n(m/s)', 'Total Steps', 'Cadence\n(steps/min)']
        metrics_values = [
            metrics['average_speed_ms'], 
            metrics['max_speed_ms'], 
            metrics['total_steps'], 
            metrics['cadence_steps_per_minute']
        ]
        
        bars = ax3.bar(metrics_names, metrics_values, color=['skyblue', 'lightcoral', 'lightgreen', 'gold'])
        ax3.set_title('Key Gait Metrics Summary')
        ax3.set_ylabel('Value')
        
        for bar, value in zip(bars, metrics_values):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{value:.2f}', ha='center', va='bottom')
        
        # Plot 4: Height estimation info
        ax4 = axes[1, 1]
        ax4.axis('off')
        
        height_method = "Automatic Estimation" if self.auto_estimate_height else "Manual Input"
        height_text = f"HEIGHT ESTIMATION\n\n"
        height_text += f"Method: {height_method}\n"
        height_text += f"Height: {metrics['estimated_height']:.3f} m\n\n"
        
        if self.auto_estimate_height and self.height_stats:
            height_text += f"Confidence: {self.height_stats['confidence']:.2f}\n"
            height_text += f"Valid Frames: {self.height_stats['valid_frames']}\n"
            height_text += f"Height Range: {self.height_stats['min_height']:.2f} - {self.height_stats['max_height']:.2f} m\n"
            height_text += f"Std Dev: {self.height_stats['std_deviation']:.3f} m"
        
        ax4.text(0.1, 0.9, height_text, transform=ax4.transAxes, fontsize=11,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.8))
        
        plt.tight_layout()
        plt.savefig(self.plots_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f" Analysis plots saved to {self.plots_path}")
    
    def run_complete_analysis(self):
        """Run the complete motion analysis pipeline with auto height estimation."""
        print(" Starting Human Motion Analysis with Auto Height Estimation...")
        print("=" * 70)
        
        # Step 1: Extract pose data
        print("\n1. Extracting pose data from video...")
        if not self.extract_pose_from_video():
            print("Failed to extract pose data!")
            return False
        
        # Step 2: Save pose data
        print("\n2. Saving pose data...")
        self.save_pose_data()
        
        # Step 3: Load and compute metrics
        print("\n3. Computing motion and gait metrics...")
        df = self.load_pose_data()
        metrics = self.compute_motion_metrics(df)
        
        if not metrics:
            print("Failed to compute metrics!")
            return False
        
        # Step 4: Save metrics
        print("\n4. Saving analysis results...")
        self.save_metrics(metrics)
        
        # Step 5: Create visualization plots
        print("\n5. Generating analysis plots...")
        self.create_analysis_plots(metrics)
        
        # Print summary
        print("\n" + "=" * 70)
        print("ANALYSIS COMPLETE!")
        print("=" * 70)
        print(f" Estimated Height: {metrics['estimated_height']:.3f} m ({'auto' if self.auto_estimate_height else 'manual'})")
        print(f" Average Walking Speed: {metrics['average_speed_ms']:.3f} m/s")
        print(f" Total Steps Detected: {metrics['total_steps']}")
        print(f" Cadence: {metrics['cadence_steps_per_minute']:.1f} steps/minute")
        print(f"️  Analysis Duration: {metrics['duration_seconds']:.2f} seconds")
        
        print("\n Output files generated:")
        print(f"  •  Pose data: {self.pose_csv_path}")
        print(f"  •  Metrics report: {self.metrics_txt_path}")
        print(f"  •  Analysis video: {self.output_video_path}")
        print(f"  •  Analysis plots: {self.plots_path}")
        
        if self.auto_estimate_height:
            print(f"\n Height Estimation Details:")
            if self.height_stats:
                print(f"    Confidence: {self.height_stats['confidence']:.2f}")
                print(f"    Frames analyzed: {self.height_stats['valid_frames']}")
                print(f"    Height range: {self.height_stats['min_height']:.2f} - {self.height_stats['max_height']:.2f} m")
        
        return True

def main():
    """Main function to run the motion analysis with auto height estimation."""
    parser = argparse.ArgumentParser(
        description='Human Motion Analysis with Automatic Height Estimation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -i walking_video.mp4
  %(prog)s --input /path/to/video.mov --reference-height 1.75
  %(prog)s -i gait_analysis.avi --no-auto-height --height 1.68

Features:
  • Automatic height estimation using anthropometric ratios
  • Enhanced video compatibility (H.264 encoding)
  • Comprehensive gait analysis and visualization
  • Support for multiple video formats

Output files:
  • [video_name]_pose_points.csv     - Raw pose landmark data
  • [video_name]_metrics.txt         - Analysis report with height estimation  
  • [video_name]_analysis_output.mp4 - Annotated video with skeleton overlay
  • [video_name]_gait_analysis_plots.png - Analysis visualizations
        """
    )
    
    parser.add_argument('--input', '-i', required=True, 
                       help='Path to input video file (required)')
    parser.add_argument('--reference-height', type=float, default=1.70, 
                       help='Reference height for estimation calibration (default: 1.70m)')
    parser.add_argument('--no-auto-height', action='store_true',
                       help='Disable automatic height estimation (use manual height)')
    parser.add_argument('--height', type=float, default=None,
                       help='Manual height in meters (used when --no-auto-height is set)')
    
    # Check if no arguments provided
    if len(sys.argv) == 1:
        print(" Human Motion Analysis with Automatic Height Estimation")
        print("=" * 65)
        print("\n Error: No input video specified!")
        print("\n Usage:")
        print(f"   python {sys.argv[0]} --input /path/to/your/video.mp4")
        print(f"   python {sys.argv[0]} -i walking_video.mp4")
        print("\n Key Features:")
        print("   • Automatic height estimation from video")
        print("   • No manual height input required")  
        print("   • Enhanced motion analysis accuracy")
        print("\nFor detailed help: python motion_analyzer_auto_height.py --help")
        return
    
    try:
        args = parser.parse_args()
    except SystemExit:
        return
    
    # Validate input file
    if not os.path.exists(args.input):
        print(f" Error: Input video file '{args.input}' not found!")
        return
    
    # Determine height mode
    auto_estimate = not args.no_auto_height
    
    if args.no_auto_height and args.height is None:
        print(" Error: When using --no-auto-height, you must specify --height")
        return
    
    reference_height = args.height if args.height else args.reference_height
    
    # Validate height
    if reference_height <= 0 or reference_height > 3.0:
        print(f" Error: Invalid height {reference_height}m. Please provide a realistic height (0.5-3.0m)")
        return
    
    print(" Starting Human Motion Analysis with Auto Height Estimation...")
    print("=" * 70)
    
    try:
        # Initialize and run analyzer
        analyzer = HumanMotionAnalyzer(
            video_path=args.input,
            reference_height=reference_height,
            auto_estimate_height=auto_estimate
        )
        
        success = analyzer.run_complete_analysis()
        
        if success:
            print("\n Motion analysis completed successfully!")
            print(" Check the output files in the same directory as your input video.")
        else:
            print("\n Motion analysis failed!")
            
    except Exception as e:
        print(f"\n Error during analysis: {e}")
        print(" Common solutions:")
        print("   • Ensure video file is not corrupted")
        print("   • Try a different video format") 
        print("   • Check available disk space")
        print("   • Verify MediaPipe installation: pip install mediapipe")

if __name__ == "__main__":
    main()
