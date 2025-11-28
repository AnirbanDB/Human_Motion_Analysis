# Sample Videos

This directory contains sample walking videos for testing the motion analysis system.

## Files

- `input.mp4` - Sample walking video 1
- `input2.mp4` - Sample walking video 2
- `Input3.mp4` - Sample walking video 3

## Usage

Run analysis on these samples:

```bash
# Analyze with automatic height estimation
python motion_analyzer.py --input samples/input.mp4

# Analyze all samples
python motion_analyzer.py --input samples/input.mp4
python motion_analyzer.py --input samples/input2.mp4
python motion_analyzer.py --input samples/Input3.mp4
```

## Adding Your Own Videos

Place your walking videos in this directory or specify the full path:

```bash
python motion_analyzer.py --input /path/to/your/video.mp4
```

### Video Requirements

- **Format**: MP4, AVI, MOV (OpenCV-supported)
- **Duration**: 5-30 seconds recommended
- **Content**: Single person walking
- **View**: Side view or slight angle
- **Quality**: 480p minimum, 1080p recommended
- **Lighting**: Good, even lighting
- **Background**: Contrasting, uncluttered
