import pygame
from pathlib import Path

class MusicPlayer:
    def __init__(self):
        pygame.mixer.init()
        self.current_music = None
        self.is_playing = False
        
    def play_music(self, music_file):
        """播放背景音乐"""
        try:
            if Path(music_file).exists():
                pygame.mixer.music.load(music_file)
                pygame.mixer.music.play(-1)  # -1表示循环播放
                self.current_music = music_file
                self.is_playing = True
        except Exception as e:
            print(f"播放音乐出错: {e}")
            
    def stop_music(self):
        """停止播放"""
        if self.is_playing:
            pygame.mixer.music.stop()
            self.is_playing = False
            
    def pause_music(self):
        """暂停播放"""
        if self.is_playing:
            pygame.mixer.music.pause()
            self.is_playing = False
            
    def unpause_music(self):
        """继续播放"""
        pygame.mixer.music.unpause()
        self.is_playing = True
