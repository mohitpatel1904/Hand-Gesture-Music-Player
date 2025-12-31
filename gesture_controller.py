"""
Gesture Controller Module
Analyzes hand landmarks to detect specific gestures for music control.
"""

import time
from utils import GESTURE_COOLDOWN, SWIPE_THRESHOLD_PX, SWIPE_TIME_WINDOW


class GestureController:
    """
    Gesture recognition controller that analyzes hand landmarks
    and detects predefined gestures with debounce logic.
    """
    
    # Gesture names
    GESTURE_NONE = "NONE"
    GESTURE_OPEN_PALM = "OPEN_PALM"
    GESTURE_CLOSED_FIST = "CLOSED_FIST"
    GESTURE_THUMB_UP = "THUMB_UP"
    GESTURE_THUMB_DOWN = "THUMB_DOWN"
    GESTURE_SWIPE_RIGHT = "SWIPE_RIGHT"
    GESTURE_SWIPE_LEFT = "SWIPE_LEFT"
    GESTURE_HAND_FLIP = "HAND_FLIP"
    
    def __init__(self, cooldown=GESTURE_COOLDOWN):
        """
        Initialize the gesture controller.
        
        Args:
            cooldown: Time in seconds before the same gesture can trigger again
        """
        self.cooldown = cooldown
        self.last_gesture_time = 0
        self.last_gesture = self.GESTURE_NONE
        
        # For swipe detection
        self.position_history = []
        self.max_history = 10
        
        # For hand flip detection
        self.last_palm_direction = None
        self.palm_flip_cooldown = 0
    
    def _count_extended_fingers(self, landmarks):
        """
        Count the number of extended fingers.
        
        Args:
            landmarks: List of (id, x, y) landmark positions
            
        Returns:
            list: [thumb, index, middle, ring, pinky] - 1 if extended, 0 if not
        """
        if len(landmarks) < 21:
            return [0, 0, 0, 0, 0]
        
        fingers = []
        
        # Thumb: Compare x-coordinate of tip (4) vs IP joint (3)
        # Note: This is simplified - actual direction depends on hand orientation
        thumb_tip = landmarks[4]
        thumb_ip = landmarks[3]
        thumb_mcp = landmarks[2]
        
        # Check if thumb is extended by comparing distance from wrist
        wrist = landmarks[0]
        thumb_extended = abs(thumb_tip[1] - wrist[1]) > abs(thumb_ip[1] - wrist[1])
        fingers.append(1 if thumb_extended else 0)
        
        # Other fingers: Compare y-coordinate of tip vs PIP joint
        # Tip should be above (lower y) PIP when extended
        finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
        finger_pips = [6, 10, 14, 18]
        
        for tip_id, pip_id in zip(finger_tips, finger_pips):
            tip = landmarks[tip_id]
            pip = landmarks[pip_id]
            # Finger is extended if tip is above PIP (lower y value)
            fingers.append(1 if tip[2] < pip[2] else 0)
        
        return fingers
    
    def _detect_thumb_direction(self, landmarks):
        """
        Detect if thumb is pointing up or down.
        
        Args:
            landmarks: List of (id, x, y) landmark positions
            
        Returns:
            str: 'up', 'down', or None
        """
        if len(landmarks) < 21:
            return None
        
        thumb_tip = landmarks[4]
        thumb_mcp = landmarks[2]
        wrist = landmarks[0]
        
        # Calculate thumb direction based on tip vs MCP position
        vertical_diff = thumb_tip[2] - thumb_mcp[2]  # y-coordinate difference
        
        # Thumb pointing up: tip is significantly above MCP
        if vertical_diff < -30:  # Tip is above MCP
            return 'up'
        # Thumb pointing down: tip is significantly below MCP
        elif vertical_diff > 30:  # Tip is below MCP
            return 'down'
        
        return None
    
    def _detect_swipe(self, current_position):
        """
        Detect swipe gestures based on hand movement.
        
        Args:
            current_position: Current (x, y) hand position
            
        Returns:
            str: SWIPE_RIGHT, SWIPE_LEFT, or None
        """
        if current_position is None:
            self.position_history.clear()
            return None
        
        current_time = time.time()
        self.position_history.append((current_position[0], current_position[1], current_time))
        
        # Keep only recent positions
        if len(self.position_history) > self.max_history:
            self.position_history.pop(0)
        
        # Need at least 3 positions to detect swipe
        if len(self.position_history) < 3:
            return None
        
        # Check movement over recent frames
        oldest = self.position_history[0]
        newest = self.position_history[-1]
        
        time_diff = newest[2] - oldest[2]
        x_diff = newest[0] - oldest[0]
        
        # Check if movement is within time window and exceeds threshold
        if time_diff < SWIPE_TIME_WINDOW and time_diff > 0.1:
            if x_diff > SWIPE_THRESHOLD_PX:
                self.position_history.clear()
                return self.GESTURE_SWIPE_RIGHT
            elif x_diff < -SWIPE_THRESHOLD_PX:
                self.position_history.clear()
                return self.GESTURE_SWIPE_LEFT
        
        return None
    
    def detect_gesture(self, landmarks, hand_position, palm_direction):
        """
        Detect the current gesture based on hand landmarks and position.
        
        Args:
            landmarks: List of (id, x, y) landmark positions
            hand_position: (x, y) center position of hand
            palm_direction: 'front' or 'back' indicating palm orientation
            
        Returns:
            str: The detected gesture name
        """
        current_time = time.time()
        
        # Check for swipe gestures first (they take priority)
        swipe = self._detect_swipe(hand_position)
        if swipe:
            if current_time - self.last_gesture_time > self.cooldown:
                self.last_gesture_time = current_time
                self.last_gesture = swipe
                return swipe
        
        # Check static gestures
        if not landmarks or len(landmarks) < 21:
            return self.GESTURE_NONE
        
        fingers = self._count_extended_fingers(landmarks)
        total_extended = sum(fingers)
        
        # Index finger only pointing (for next/previous) - CHECK FIRST
        if fingers[1] == 1 and fingers[0] == 0 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
            # Check if pointing right or left based on index finger tip vs wrist
            index_tip = landmarks[8]  # Index fingertip
            wrist = landmarks[0]
            
            # If index tip is significantly to the right of wrist = pointing right
            if index_tip[1] > wrist[1] + 50:
                gesture = self.GESTURE_SWIPE_RIGHT  # Next song
            # If index tip is significantly to the left of wrist = pointing left
            elif index_tip[1] < wrist[1] - 50:
                gesture = self.GESTURE_SWIPE_LEFT  # Previous song
            else:
                gesture = self.GESTURE_NONE
        # Two fingers (index + middle) for folder switch
        elif fingers[1] == 1 and fingers[2] == 1 and fingers[0] == 0 and fingers[3] == 0 and fingers[4] == 0:
            gesture = self.GESTURE_HAND_FLIP  # Using HAND_FLIP constant for folder switch
        # Open palm: All 5 fingers extended
        elif total_extended >= 4:  # Allow some tolerance
            gesture = self.GESTURE_OPEN_PALM
        # Closed fist: No fingers extended
        elif total_extended == 0:
            gesture = self.GESTURE_CLOSED_FIST
        # Thumb up/down: Only thumb extended
        elif fingers[0] == 1 and sum(fingers[1:]) == 0:
            thumb_dir = self._detect_thumb_direction(landmarks)
            if thumb_dir == 'up':
                gesture = self.GESTURE_THUMB_UP
            elif thumb_dir == 'down':
                gesture = self.GESTURE_THUMB_DOWN
            else:
                gesture = self.GESTURE_NONE
        else:
            gesture = self.GESTURE_NONE
        
        # Apply cooldown for static gestures (except NONE)
        if gesture != self.GESTURE_NONE:
            if gesture != self.last_gesture or (current_time - self.last_gesture_time > self.cooldown):
                self.last_gesture_time = current_time
                self.last_gesture = gesture
                return gesture
        
        return self.GESTURE_NONE
    
    def get_gesture_display_name(self, gesture):
        """
        Get a human-readable display name for a gesture.
        
        Args:
            gesture: The gesture constant
            
        Returns:
            str: Human-readable gesture name
        """
        display_names = {
            self.GESTURE_NONE: "No Gesture",
            self.GESTURE_OPEN_PALM: "✋ Open Palm - PLAY",
            self.GESTURE_CLOSED_FIST: "✊ Closed Fist - PAUSE",
            self.GESTURE_THUMB_UP: "👍 Thumb Up - VOL+",
            self.GESTURE_THUMB_DOWN: "👎 Thumb Down - VOL-",
            self.GESTURE_SWIPE_RIGHT: "👉 Point Right - NEXT",
            self.GESTURE_SWIPE_LEFT: "👈 Point Left - PREV",
            self.GESTURE_HAND_FLIP: "✌️ Two Fingers - FOLDER",
        }
        return display_names.get(gesture, gesture)
