# Base dependencies
# -----------------
import io
import threading
from typing import List, Optional

# 3rd-party dependencies
# ----------------------
import pyaudio
import wave


class AudioRecorder:
    """ AudioRecorder class to handle audio recording using PyAudio and wave."""
    
    def __init__(self, sample_rate=16000, channels=1, chunk_size=1024):
        """ Initialize the audio recorder.

        Args:
            sample_rate (int, optional): _description_. Defaults to 16000.
            channels (int, optional): _description_. Defaults to 1.
            chunk_size (int, optional): _description_. Defaults to 1024.
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.audio = pyaudio.PyAudio()
        self.stream: Optional[pyaudio.Stream] = None
        self.recording = False
        self.frames: List[bytes] = []
        self.lock = threading.Lock()
        
    def start_recording(self):
        """ Start recording audio opening a PyAudio stream."""
        with self.lock:
            if self.recording:
                return
            
            self.frames = []
            self.recording = True
            
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            self.stream.start_stream()
    
    def stop_recording(self) -> bytes:
        """ Stop recording audio and return the recorded data in WAV format.

        Returns:
            bytes: Recorded audio data in WAV format.
        """
        with self.lock:
            if not self.recording:
                return b''
            
            self.recording = False
            
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
                self.stream = None
            
            # Convert frames to WAV format
            return self._frames_to_wav()
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """ Callback function for audio stream."""
        if self.recording:
            self.frames.append(in_data)
        return (in_data, pyaudio.paContinue)
    
    def _frames_to_wav(self) -> bytes:
        """ Convert recorded frames to WAV format using wave."""
        if not self.frames:
            return b''
        
        # Create WAV file in memory
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, 'wb') as wav_file:
            wav_file.setnchannels(self.channels)
            wav_file.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(b''.join(self.frames))
        
        wav_buffer.seek(0)
        return wav_buffer.read()
    
    def cleanup(self):
        """ Clean up resources."""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.audio.terminate()