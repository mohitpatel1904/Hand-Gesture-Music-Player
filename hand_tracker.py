"""
Hand Tracker Module
Uses MediaPipe Hand Landmarker (Tasks API) to detect and track 21 hand landmarks in real-time.
Compatible with MediaPipe 0.10.31+
"""

import cv2
import numpy as np
import urllib.request
import os
from utils import MIN_DETECTION_CONFIDENCE, MIN_TRACKING_CONFIDENCE

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Hand connections for drawing
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),  # Thumb
    (0, 5), (5, 6), (6, 7), (7, 8),  # Index
    (0, 9), (9, 10), (10, 11), (11, 12),  # Middle
    (0, 13), (13, 14), (14, 15), (15, 16),  # Ring
    (0, 17), (17, 18), (18, 19), (19, 20),  # Pinky
    (5, 9), (9, 13), (13, 17)  # Palm
]

MODEL_PATH = "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"


def download_model():
    """Download the hand landmarker model if not present."""
    if not os.path.exists(MODEL_PATH):
        print("Downloading hand landmarker model...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
        print("Model downloaded successfully!")


class HandTracker:
    """
    Hand tracking class using MediaPipe Hand Landmarker (Tasks API).
    Detects hand landmarks and provides visualization utilities.
    """
    
    def __init__(self, max_hands=1, detection_confidence=MIN_DETECTION_CONFIDENCE,
                 tracking_confidence=MIN_TRACKING_CONFIDENCE):
        """
        Initialize the hand tracker.
        """
        # Download model if needed
        download_model()
        
        # Create hand landmarker options
        base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence
        )
        
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.results = None
        self.frame_shape = None
    
    def find_hands(self, frame, draw=True):
        """
        Process a frame to find hands and optionally draw landmarks.
        """
        self.frame_shape = frame.shape
        
        # Convert BGR to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detect hands
        self.results = self.detector.detect(mp_image)
        
        # Draw landmarks if hands detected
        if self.results.hand_landmarks and draw:
            h, w, _ = frame.shape
            for hand_landmarks in self.results.hand_landmarks:
                # Draw connections
                for connection in HAND_CONNECTIONS:
                    start_idx, end_idx = connection
                    start = hand_landmarks[start_idx]
                    end = hand_landmarks[end_idx]
                    
                    start_point = (int(start.x * w), int(start.y * h))
                    end_point = (int(end.x * w), int(end.y * h))
                    
                    cv2.line(frame, start_point, end_point, (0, 255, 0), 2)
                
                # Draw landmarks
                for landmark in hand_landmarks:
                    cx, cy = int(landmark.x * w), int(landmark.y * h)
                    cv2.circle(frame, (cx, cy), 5, (255, 0, 0), -1)
        
        return frame
    
    def get_landmark_positions(self, frame, hand_index=0):
        """
        Get the pixel positions of all 21 hand landmarks.
        """
        landmark_list = []
        
        if self.results and self.results.hand_landmarks:
            if hand_index < len(self.results.hand_landmarks):
                hand = self.results.hand_landmarks[hand_index]
                h, w, _ = frame.shape
                
                for id, landmark in enumerate(hand):
                    cx, cy = int(landmark.x * w), int(landmark.y * h)
                    landmark_list.append((id, cx, cy))
        
        return landmark_list
    
    def get_hand_center(self, frame, hand_index=0):
        """
        Get the center point of the hand (wrist position).
        """
        landmarks = self.get_landmark_positions(frame, hand_index)
        if landmarks:
            return (landmarks[0][1], landmarks[0][2])
        return None
    
    def get_palm_direction(self, frame, hand_index=0):
        """
        Determine if the palm is facing the camera or away.
        """
        if not self.results or not self.results.hand_landmarks:
            return None
        
        if hand_index >= len(self.results.hand_landmarks):
            return None
        
        hand = self.results.hand_landmarks[hand_index]
        
        # Get handedness (left or right hand)
        handedness = None
        if self.results.handedness:
            handedness = self.results.handedness[hand_index][0].category_name
        
        # Compare x-coordinates of thumb tip (4) and pinky tip (20)
        thumb_tip_x = hand[4].x
        pinky_tip_x = hand[20].x
        
        # For right hand: if thumb is to the left of pinky, palm faces camera
        if handedness == 'Right':
            return 'front' if thumb_tip_x < pinky_tip_x else 'back'
        else:  # Left hand
            return 'front' if thumb_tip_x > pinky_tip_x else 'back'
    
    def release(self):
        """Release resources."""
        self.detector.close()
