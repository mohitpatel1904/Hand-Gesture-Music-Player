"""
Music Player Module
Handles audio playback using Pygame mixer with folder-based organization.
"""

import os
import pygame
from utils import AUDIO_EXTENSIONS, DEFAULT_VOLUME, VOLUME_STEP


class MusicPlayer:
    """
    Music player class that manages audio playback from multiple folders.
    Supports play, pause, next, previous, volume control, and folder switching.
    """
    
    def __init__(self, music_directory="music"):
        """
        Initialize the music player.
        
        Args:
            music_directory: Base directory containing music folders
        """
        pygame.mixer.init()
        
        self.music_dir = music_directory
        self.folders = []
        self.current_folder_index = 0
        self.songs = []
        self.current_song_index = 0
        self.is_playing = False
        self.volume = DEFAULT_VOLUME
        
        pygame.mixer.music.set_volume(self.volume)
        
        # Load folders and songs
        self._load_folders()
        if self.folders:
            self._load_songs_from_folder()
    
    def _load_folders(self):
        """Load all subdirectories from the music directory."""
        if not os.path.exists(self.music_dir):
            os.makedirs(self.music_dir)
            # Create default folders
            os.makedirs(os.path.join(self.music_dir, "folder1"), exist_ok=True)
            os.makedirs(os.path.join(self.music_dir, "folder2"), exist_ok=True)
            print(f"Created music folders: {self.music_dir}/folder1 and folder2")
        
        self.folders = []
        for item in sorted(os.listdir(self.music_dir)):
            item_path = os.path.join(self.music_dir, item)
            if os.path.isdir(item_path):
                self.folders.append(item)
        
        if not self.folders:
            # Create default folders if none exist
            os.makedirs(os.path.join(self.music_dir, "folder1"), exist_ok=True)
            os.makedirs(os.path.join(self.music_dir, "folder2"), exist_ok=True)
            self.folders = ["folder1", "folder2"]
            print("Created default music folders: folder1, folder2")
    
    def _load_songs_from_folder(self):
        """Load all songs from the current folder."""
        self.songs = []
        
        if not self.folders:
            return
        
        folder_path = os.path.join(self.music_dir, self.folders[self.current_folder_index])
        
        if os.path.exists(folder_path):
            for file in sorted(os.listdir(folder_path)):
                if file.lower().endswith(AUDIO_EXTENSIONS):
                    self.songs.append(file)
        
        self.current_song_index = 0
        
        if self.songs:
            print(f"Loaded {len(self.songs)} songs from {self.folders[self.current_folder_index]}")
        else:
            print(f"No songs found in {self.folders[self.current_folder_index]}")
    
    def get_current_song_path(self):
        """Get the full path of the current song."""
        if not self.songs or not self.folders:
            return None
        
        folder = self.folders[self.current_folder_index]
        song = self.songs[self.current_song_index]
        return os.path.join(self.music_dir, folder, song)
    
    def play(self):
        """Play or resume the current song."""
        if not self.songs:
            print("No songs to play!")
            return False
        
        if self.is_playing:
            return True  # Already playing
        
        song_path = self.get_current_song_path()
        if song_path and os.path.exists(song_path):
            try:
                if pygame.mixer.music.get_busy():
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.load(song_path)
                    pygame.mixer.music.play()
                self.is_playing = True
                print(f"Playing: {self.songs[self.current_song_index]}")
                return True
            except Exception as e:
                print(f"Error playing song: {e}")
                return False
        return False
    
    def pause(self):
        """Pause the current song."""
        if self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False
            print("Paused")
            return True
        return False
    
    def next_song(self):
        """Play the next song in the current folder."""
        if not self.songs:
            return False
        
        self.current_song_index = (self.current_song_index + 1) % len(self.songs)
        self._play_current()
        print(f"Next: {self.songs[self.current_song_index]}")
        return True
    
    def previous_song(self):
        """Play the previous song in the current folder."""
        if not self.songs:
            return False
        
        self.current_song_index = (self.current_song_index - 1) % len(self.songs)
        self._play_current()
        print(f"Previous: {self.songs[self.current_song_index]}")
        return True
    
    def _play_current(self):
        """Internal method to play the current song."""
        song_path = self.get_current_song_path()
        if song_path and os.path.exists(song_path):
            try:
                pygame.mixer.music.load(song_path)
                pygame.mixer.music.play()
                self.is_playing = True
            except Exception as e:
                print(f"Error playing song: {e}")
    
    def switch_folder(self):
        """Switch to the next music folder."""
        if not self.folders:
            return False
        
        self.current_folder_index = (self.current_folder_index + 1) % len(self.folders)
        self._load_songs_from_folder()
        
        print(f"Switched to folder: {self.folders[self.current_folder_index]}")
        
        # Start playing if there are songs
        if self.songs and self.is_playing:
            self._play_current()
        
        return True
    
    def volume_up(self):
        """Increase the volume."""
        self.volume = min(1.0, self.volume + VOLUME_STEP)
        pygame.mixer.music.set_volume(self.volume)
        print(f"Volume: {int(self.volume * 100)}%")
        return self.volume
    
    def volume_down(self):
        """Decrease the volume."""
        self.volume = max(0.0, self.volume - VOLUME_STEP)
        pygame.mixer.music.set_volume(self.volume)
        print(f"Volume: {int(self.volume * 100)}%")
        return self.volume
    
    def get_current_song_name(self):
        """Get the name of the current song."""
        if self.songs:
            return self.songs[self.current_song_index]
        return "No song loaded"
    
    def get_current_folder_name(self):
        """Get the name of the current folder."""
        if self.folders:
            return self.folders[self.current_folder_index]
        return "No folder"
    
    def get_folders(self):
        """Get list of all music folders."""
        return self.folders
    
    def get_status(self):
        """Get current playback status."""
        return {
            'song': self.get_current_song_name(),
            'folder': self.get_current_folder_name(),
            'is_playing': self.is_playing,
            'volume': int(self.volume * 100),
            'song_index': f"{self.current_song_index + 1}/{len(self.songs)}" if self.songs else "0/0"
        }
    
    def cleanup(self):
        """Clean up resources."""
        pygame.mixer.music.stop()
        pygame.mixer.quit()
