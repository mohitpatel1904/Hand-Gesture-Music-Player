"""
Gesture-Controlled Music Player
Main application loop that integrates hand tracking, gesture recognition, and music playback.

Controls:
- Open Palm (5 fingers): Play/Resume music
- Closed Fist: Pause music
- Swipe Right: Next song
- Swipe Left: Previous song
- Hand Flip/Rotate: Switch folder
- Thumb Up: Volume up
- Thumb Down: Volume down
- Press 'q' or ESC to quit
"""

import cv2
import time
import os

# Change to script directory to ensure relative imports work
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from hand_tracker import HandTracker
from gesture_controller import GestureController
from music_player import MusicPlayer
from utils import (
    FRAME_WIDTH, FRAME_HEIGHT, 
    draw_text_with_background,
    UI_COLOR_PRIMARY, UI_COLOR_SECONDARY, UI_COLOR_ALERT
)


def main():
    """Main application loop."""
    print("=" * 50)
    print("  GESTURE-CONTROLLED MUSIC PLAYER")
    print("=" * 50)
    print("\nInitializing components...")
    
    # Initialize components
    hand_tracker = HandTracker()
    gesture_controller = GestureController()
    music_player = MusicPlayer("music")
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    
    if not cap.isOpened():
        print("ERROR: Could not open webcam!")
        return
    
    print("\n✓ Webcam initialized")
    print("✓ Hand tracker ready")
    print("✓ Gesture controller ready")
    print(f"✓ Music player ready - {len(music_player.get_folders())} folders found")
    
    print("\n" + "-" * 50)
    print("GESTURE CONTROLS:")
    print("-" * 50)
    print("✋ Open Palm     → Play/Resume")
    print("✊ Closed Fist   → Pause")
    print("👉 Point Right   → Next Song (index finger pointing right)")
    print("👈 Point Left    → Previous Song (index finger pointing left)")
    print("✌️ Two Fingers   → Switch Folder")
    print("👍 Thumb Up      → Volume Up")
    print("👎 Thumb Down    → Volume Down")
    print("-" * 50)
    print("\nPress 'q' or ESC to quit\n")
    
    # FPS calculation
    prev_time = time.time()
    fps = 0
    
    # Last detected gesture for display
    last_display_gesture = "Waiting for gesture..."
    gesture_display_time = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process hand tracking
            frame = hand_tracker.find_hands(frame, draw=True)
            landmarks = hand_tracker.get_landmark_positions(frame)
            hand_position = hand_tracker.get_hand_center(frame)
            palm_direction = hand_tracker.get_palm_direction(frame)
            
            # Detect gesture
            gesture = gesture_controller.detect_gesture(landmarks, hand_position, palm_direction)
            
            # Handle gesture actions
            if gesture != GestureController.GESTURE_NONE:
                last_display_gesture = gesture_controller.get_gesture_display_name(gesture)
                gesture_display_time = time.time()
                
                if gesture == GestureController.GESTURE_OPEN_PALM:
                    music_player.play()
                elif gesture == GestureController.GESTURE_CLOSED_FIST:
                    music_player.pause()
                elif gesture == GestureController.GESTURE_SWIPE_RIGHT:
                    music_player.next_song()
                elif gesture == GestureController.GESTURE_SWIPE_LEFT:
                    music_player.previous_song()
                elif gesture == GestureController.GESTURE_HAND_FLIP:
                    music_player.switch_folder()
                elif gesture == GestureController.GESTURE_THUMB_UP:
                    music_player.volume_up()
                elif gesture == GestureController.GESTURE_THUMB_DOWN:
                    music_player.volume_down()
            
            # Clear gesture display after 2 seconds
            if time.time() - gesture_display_time > 2:
                if landmarks:
                    last_display_gesture = "Hand detected - waiting..."
                else:
                    last_display_gesture = "Show your hand to control"
            
            # Calculate FPS
            current_time = time.time()
            fps = 1 / (current_time - prev_time) if (current_time - prev_time) > 0 else 0
            prev_time = current_time
            
            # Get music status
            status = music_player.get_status()
            
            # Draw UI overlay
            # Title
            draw_text_with_background(frame, "Gesture Music Player", (10, 30), 
                                      font_scale=0.7, color=(255, 255, 255))
            
            # FPS
            draw_text_with_background(frame, f"FPS: {int(fps)}", (FRAME_WIDTH - 100, 30),
                                      font_scale=0.5, color=(200, 200, 200))
            
            # Current gesture
            gesture_color = UI_COLOR_PRIMARY if gesture != GestureController.GESTURE_NONE else UI_COLOR_SECONDARY
            draw_text_with_background(frame, f"Gesture: {last_display_gesture}", (10, 70),
                                      font_scale=0.6, color=gesture_color)
            
            # Playback status
            play_status = "▶ PLAYING" if status['is_playing'] else "⏸ PAUSED"
            play_color = UI_COLOR_PRIMARY if status['is_playing'] else UI_COLOR_ALERT
            draw_text_with_background(frame, play_status, (10, FRAME_HEIGHT - 90),
                                      font_scale=0.6, color=play_color)
            
            # Current folder
            draw_text_with_background(frame, f"Folder: {status['folder']}", (10, FRAME_HEIGHT - 60),
                                      font_scale=0.5, color=UI_COLOR_SECONDARY)
            
            # Current song
            song_display = status['song'][:40] + "..." if len(status['song']) > 40 else status['song']
            draw_text_with_background(frame, f"Song: {song_display}", (10, FRAME_HEIGHT - 30),
                                      font_scale=0.5, color=(255, 255, 255))
            
            # Volume bar
            vol_text = f"Vol: {status['volume']}%"
            draw_text_with_background(frame, vol_text, (FRAME_WIDTH - 100, FRAME_HEIGHT - 30),
                                      font_scale=0.5, color=UI_COLOR_SECONDARY)
            
            # Track info
            track_info = f"Track: {status['song_index']}"
            draw_text_with_background(frame, track_info, (FRAME_WIDTH - 100, FRAME_HEIGHT - 60),
                                      font_scale=0.5, color=(200, 200, 200))
            
            # Display frame
            cv2.imshow("Gesture Music Player", frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:  # 'q' or ESC
                print("\nExiting...")
                break
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        # Cleanup
        print("Cleaning up resources...")
        cap.release()
        cv2.destroyAllWindows()
        hand_tracker.release()
        music_player.cleanup()
        print("Goodbye!")


if __name__ == "__main__":
    main()
