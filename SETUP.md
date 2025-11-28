# Setup Guide

Complete installation and setup instructions for the Human Motion Analysis project.

## Prerequisites

- **Python**: 3.8 or higher (3.12 recommended)
- **Operating System**: Windows, macOS, or Linux
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 500MB for dependencies + space for videos

## Installation Methods

### Method 1: Using pip (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/human-motion-analysis.git
   cd human-motion-analysis
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Activate on macOS/Linux:
   source venv/bin/activate
   
   # Activate on Windows:
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation**
   ```bash
   python motion_analyzer.py --help
   ```

### Method 2: Using Conda

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/human-motion-analysis.git
   cd human-motion-analysis
   ```

2. **Create conda environment**
   ```bash
   conda create -n motion-analysis python=3.12
   conda activate motion-analysis
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Method 3: Jupyter Notebook Setup

1. **Install Jupyter** (if not already installed)
   ```bash
   pip install jupyter ipykernel
   ```

2. **Register kernel**
   ```bash
   python -m ipykernel install --user --name=motion-analysis --display-name="Motion Analysis"
   ```

3. **Launch notebook**
   ```bash
   jupyter notebook gait_analysis.ipynb
   ```

4. **Select kernel**: Choose "Motion Analysis" from the Kernel menu

## Dependency Details

The project requires these core packages (installed via requirements.txt):

```
mediapipe>=0.10.13    # Pose estimation AI model
opencv-python>=4.8.0  # Video processing and computer vision
numpy>=1.24.0         # Numerical computing
pandas>=2.0.0         # Data manipulation
matplotlib>=3.7.0     # Plotting and visualization
scipy>=1.11.0         # Signal processing for step detection
seaborn>=0.12.0       # Statistical visualizations
```

### Optional Dependencies

For development and testing:
```bash
pip install pytest black flake8
```

For enhanced video codec support:
```bash
pip install opencv-contrib-python
```

## Troubleshooting Installation

### Issue: MediaPipe import error

**Error**: `AttributeError: 'google.protobuf.pyext._message.FieldDescriptor'`

**Solution**:
```bash
# Downgrade protobuf
pip uninstall protobuf
pip install protobuf==4.25.8
```

### Issue: OpenCV video codec error

**Error**: `Could not open video file` or codec warnings

**Solution**:
```bash
# Install opencv-contrib-python for more codecs
pip uninstall opencv-python
pip install opencv-contrib-python
```

### Issue: ImportError on macOS

**Error**: `ImportError: dlopen failed` or library loading errors

**Solution**:
```bash
# Install/update system dependencies
brew install ffmpeg
```

### Issue: Jupyter kernel not found

**Error**: Kernel doesn't appear in Jupyter notebook

**Solution**:
```bash
# Re-register the kernel
python -m ipykernel install --user --name=motion-analysis --display-name="Motion Analysis"
```

### Issue: Permission errors on Linux

**Solution**:
```bash
# Use --user flag for pip
pip install --user -r requirements.txt
```

## Platform-Specific Notes

### macOS
- Ensure Command Line Tools are installed: `xcode-select --install`
- May need to install ffmpeg: `brew install ffmpeg`

### Windows
- Use Anaconda/Miniconda for easier dependency management
- Install Visual C++ Redistributable if needed
- Use Git Bash or PowerShell for terminal commands

### Linux
- Install system dependencies: `sudo apt-get install python3-dev libgl1`
- May need: `sudo apt-get install ffmpeg libsm6 libxext6`

## Verifying Installation

Run these commands to verify everything is working:

```bash
# Check Python version
python --version

# Test MediaPipe
python -c "import mediapipe as mp; print('MediaPipe version:', mp.__version__)"

# Test OpenCV
python -c "import cv2; print('OpenCV version:', cv2.__version__)"

# Run on sample video
python motion_analyzer.py --input samples/input.mp4
```

Expected output files:
- `input_pose_points.csv`
- `input_metrics.txt`
- `input_analysis_output.mp4`
- `input_gait_analysis_plots.png`

## Quick Test

Test with a sample video:

```bash
# Run analysis
python motion_analyzer.py --input samples/input.mp4

# Check output
ls -lh input_*
```

## Performance Optimization

### For faster processing:
```python
# In motion_analyzer.py, reduce model complexity:
model_complexity = 0  # Lite model (fastest)
```

### For better accuracy:
```python
# Use heavier model:
model_complexity = 2  # Heavy model (slowest, most accurate)
```

### GPU Acceleration

MediaPipe automatically uses GPU if available. Ensure:
- CUDA drivers installed (NVIDIA GPUs)
- Appropriate GPU-enabled packages

## Environment Variables

Optional environment variables:

```bash
# Set MediaPipe logging level
export GLOG_minloglevel=2

# Disable GPU (force CPU)
export CUDA_VISIBLE_DEVICES=-1
```

## Updating

To update to the latest version:

```bash
cd human-motion-analysis
git pull origin main
pip install -r requirements.txt --upgrade
```

## Uninstallation

To remove the project:

```bash
# Deactivate environment
deactivate  # or: conda deactivate

# Remove environment
rm -rf venv/  # or: conda env remove -n motion-analysis

# Remove project
cd ..
rm -rf human-motion-analysis/
```

## Getting Help

If you encounter issues:

1. Check this setup guide
2. Review [Troubleshooting section in README](README.md#-troubleshooting)
3. Search [existing issues](https://github.com/yourusername/human-motion-analysis/issues)
4. Create a new issue with:
   - Error message
   - Python version (`python --version`)
   - OS and version
   - Steps to reproduce

## Next Steps

After installation:

1. **Run sample analysis**: `python motion_analyzer.py --input samples/input.mp4`
2. **Explore notebook**: `jupyter notebook gait_analysis.ipynb`
3. **Test on your videos**: Place videos in `samples/` or specify path
4. **Read documentation**: Check `README.md` for advanced features

---

**Installation successful? Start analyzing!**
