# Configuration constants for the gesture music player

# Gesture cooldown in seconds (prevents repeated triggers)
GESTURE_COOLDOWN = 0.8

# Swipe detection thresholds
SWIPE_THRESHOLD_PX = 60   # Minimum pixels to detect swipe (lowered for easier detection)
SWIPE_TIME_WINDOW = 0.8   # Maximum time window for swipe (seconds)

# Hand tracking confidence thresholds
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.7

# Volume settings
VOLUME_STEP = 0.1  # Volume change per gesture (0.0 to 1.0)
DEFAULT_VOLUME = 0.5

# Supported audio formats
AUDIO_EXTENSIONS = ('.mp3', '.wav', '.ogg')

# Display settings
FONT_SCALE = 0.8
FONT_THICKNESS = 2
UI_COLOR_PRIMARY = (0, 255, 0)      # Green
UI_COLOR_SECONDARY = (255, 255, 0)  # Cyan
UI_COLOR_ALERT = (0, 0, 255)        # Red
UI_BG_COLOR = (0, 0, 0)             # Black

# Frame dimensions
FRAME_WIDTH = 640
FRAME_HEIGHT = 480


def calculate_distance(point1, point2):
    """Calculate Euclidean distance between two points."""
    import math
    return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def draw_text_with_background(frame, text, position, font_scale=FONT_SCALE, 
                               color=UI_COLOR_PRIMARY, thickness=FONT_THICKNESS,
                               bg_color=UI_BG_COLOR, padding=5):
    """Draw text with a background rectangle for better visibility."""
    import cv2
    
    font = cv2.FONT_HERSHEY_SIMPLEX
    text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
    
    x, y = position
    # Draw background rectangle
    cv2.rectangle(frame, 
                  (x - padding, y - text_size[1] - padding),
                  (x + text_size[0] + padding, y + padding),
                  bg_color, -1)
    
    # Draw text
    cv2.putText(frame, text, (x, y), font, font_scale, color, thickness)
    
    return frame
