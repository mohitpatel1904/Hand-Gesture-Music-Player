# 🎵 Gesture-Controlled Music Player

A hands-free music player powered by Computer Vision that lets you control music playback using hand gestures through your webcam.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green.svg)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-orange.svg)

## ✨ Features

- **Real-time Hand Tracking**: Uses MediaPipe to detect 21 hand landmarks
- **7 Gesture Controls**: Control playback, volume, and navigation without touching your keyboard
- **Multi-Folder Support**: Organize music into folders and switch between them
- **Visual Feedback**: See hand landmarks and current status on screen
- **Debounce Logic**: Prevents accidental repeated triggers

## 🎮 Gesture Controls

| Gesture | Action | Description |
|---------|--------|-------------|
| ✋ Open Palm | **Play/Resume** | Show all 5 fingers to start music |
| ✊ Closed Fist | **Pause** | Make a fist to pause playback |
| 👉 Point Right | **Next Song** | Point index finger to the right |
| 👈 Point Left | **Previous Song** | Point index finger to the left |
| ✌️ Two Fingers | **Switch Folder** | Show index + middle fingers (peace sign) |
| 👍 Thumb Up | **Volume Up** | Show only thumb pointing up |
| 👎 Thumb Down | **Volume Down** | Show only thumb pointing down |

## 📁 Project Structure

```
gesture_music_player/
├── main.py              # Main application loop
├── hand_tracker.py      # MediaPipe hand detection
├── gesture_controller.py # Gesture recognition logic
├── music_player.py      # Pygame audio playback
├── utils.py             # Configuration & utilities
├── requirements.txt     # Dependencies
├── README.md           # This file
└── music/
    ├── folder1/         # Add your songs here
    │   ├── song1.mp3
    │   └── song2.mp3
    └── folder2/         # Another playlist
        ├── song3.mp3
        └── song4.mp3
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd gesture_music_player
pip install -r requirements.txt
```

### 2. Add Your Music

Add `.mp3`, `.wav`, or `.ogg` files to the `music/folder1/` and `music/folder2/` directories.

### 3. Run the Application

```bash
python main.py
```

### 4. Control with Gestures

- Position yourself in front of your webcam
- Show your hand clearly within the frame
- Use the gestures listed above to control playback
- Press `q` or `ESC` to quit

## ⚙️ Configuration

Edit `utils.py` to customize:

```python
GESTURE_COOLDOWN = 0.8    # Seconds between gesture triggers
SWIPE_THRESHOLD_PX = 100  # Pixels for swipe detection
VOLUME_STEP = 0.1         # Volume change per gesture
DEFAULT_VOLUME = 0.5      # Starting volume (0.0 - 1.0)
```

## 🎯 Tips for Best Performance

1. **Good Lighting**: Ensure your hand is well-lit
2. **Clear Background**: Avoid busy backgrounds
3. **Hand Distance**: Keep hand 1-3 feet from camera
4. **Slow Movements**: Make deliberate gestures (except swipes)
5. **One Hand**: Use only one hand for consistent detection

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| No webcam detected | Check camera connection, try `cv2.VideoCapture(1)` |
| No songs playing | Add audio files to `music/folder1/` |
| Gestures not detected | Improve lighting, keep hand in frame |
| Audio not working | Install pygame properly: `pip install pygame` |

## 🛠️ Tech Stack

- **Python 3.8+**
- **OpenCV** - Video capture and display
- **MediaPipe** - Hand landmark detection
- **Pygame** - Audio playback
- **NumPy** - Numerical operations

## 📋 Requirements

- Webcam
- Python 3.8 or higher
- Audio files in supported formats (MP3, WAV, OGG)

## 🎓 How It Works

1. **Capture**: OpenCV captures frames from webcam
2. **Detect**: MediaPipe identifies 21 hand landmarks
3. **Analyze**: Gesture controller interprets finger positions and movement
4. **Action**: Music player executes the corresponding command
5. **Display**: UI shows status and visual feedback

## 📄 License

This project is open source and available under the MIT License.

---

Made with ❤️ using Computer Vision
