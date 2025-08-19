# Base dependencies 
# ------------------
from pynput import keyboard
from typing import Callable

"""
KeyboardListener class to handle keyboard events for starting and stopping recording.
"""
class KeyboardListener:
    def __init__(self, on_start_recording: Callable, on_stop_recording: Callable):
        """

        Args:
            on_start_recording (Callable): callback function when recording starts
            on_stop_recording (Callable): callback function when recording stops
        """
        self.on_start_recording = on_start_recording
        self.on_stop_recording = on_stop_recording
        self.is_recording = False
        self.running = True
        self.space_pressed = False
        self.listener = None
        
    def start(self):
        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        )
        self.listener.start()
    
    def _on_press(self, key):
        try:    
            # space key starts/stops recording
            if key == keyboard.Key.space:
                if not self.space_pressed:
                    self.space_pressed = True
                    self.is_recording = not self.is_recording
                    if self.is_recording:
                        self.on_stop_recording()
                    else:
                        self.on_start_recording()

            # ESC key stops the listener
            elif key == keyboard.Key.esc:
                self.running = False
                self.stop()
                return False
            
        except Exception as e:
            print(f"Keyboard listener error: {e}")
    
    def _on_release(self, key):
        try:
            if key == keyboard.Key.space:
                self.space_pressed = False
                
        except Exception as e:
            print(f"Keyboard listener error: {e}")
    
    def stop(self):
        self.running = False
        if self.listener:
            self.listener.stop()