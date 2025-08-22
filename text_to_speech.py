# Base dependencies
# -----------------
import os
from typing import Optional, List, Literal

# 3rd-party dependencies
# ---------------------
import torch
import numpy as np
import pyaudio
import threading

from scipy.io.wavfile import write as write_wav

# Bark config
os.environ["SUNO_ENABLE_MPS"] = "True" # False unless you have Apple Silicon GPU 
os.environ["SUNO_OFFLOAD_CPU"] = "True" # False unless you have GPU/MPS support
os.environ["SUNO_USE_SMALL_MODELS"] = "False"

from bark import generate_audio, preload_models, SAMPLE_RATE



# Fix for PyTorch 2.6+ compatibility with Bark
_original_torch_load = torch.load

def patched_torch_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return _original_torch_load(*args, **kwargs)

torch.load = patched_torch_load


class TextToSpeech:
    def __init__(
        self,
        speaker: str = "v2/en_speaker_9",
        model_size: Literal["small", "normal"] = "normal",
        preload: bool = True
    ):
        """Initialize the TextToSpeech class.

        Args:
            speaker (str): the prompt name of one [Bark available speaker](https://suno-ai.notion.site/8b8e8749ed514b0cbf3f699013548683?v=bc67cff786b04b50b3ceb756fd05f68c&p=354240c3609a44edbc3ee4b9b49056f3&pm=s). Defaults to None.
            model_size (Literal[&quot;small&quot;, &quot;normal&quot;], optional): the size of the . Defaults to "normal".
            preload (bool, optional): determines whether to preload bark models or not. Defaults to True.
        """
        self.speaker = speaker
        self.sample_rate = SAMPLE_RATE
        self.model_size = model_size
        
        if preload:
            preload_models()
        
        self.audio_player = pyaudio.PyAudio()
        self._playing = False
        self._play_thread = None      
        
    
    def generate(
        self,
        text: str,
        speaker: Optional[str] = None,
        temperature: float = 0.7,
    ) -> np.ndarray:
        current_speaker = speaker or self.speaker
        
        audio_array = generate_audio(
            text,
            history_prompt=current_speaker,
            text_temp=temperature,
            waveform_temp=temperature
        )
        
        return audio_array
    
    def speak(
        self,
        text: str,
        speaker: Optional[str] = None,
        temperature: float = 0.7,
        blocking: bool = True
    ):
        audio_array = self.generate(text, speaker, temperature)
        
        if blocking:
            self._play_audio(audio_array)
        else:
            self._play_thread = threading.Thread(
                target=self._play_audio,
                args=(audio_array,)
            )
            self._play_thread.start()
    
    def _play_audio(self, audio_array: np.ndarray):
        self._playing = True
        
        audio_int16 = (audio_array * 32767).astype(np.int16)
        
        stream = self.audio_player.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            output=True
        )
        
        try:
            stream.write(audio_int16.tobytes())
        finally:
            stream.stop_stream()
            stream.close()
            self._playing = False
    
    def save_to_file(
        self,
        text: str,
        output_path: str,
        speaker: Optional[str] = None,
        temperature: float = 0.7,
        min_eos_p: float = 0.05
    ) -> str:
        audio_array = self.generate(text, speaker, temperature)
        
        audio_int16 = (audio_array * 32767).astype(np.int16)
        
        write_wav(output_path, self.sample_rate, audio_int16)
        
        return output_path
    
    def generate_multiple(
        self,
        texts: List[str],
        speaker: Optional[str] = None,
        temperature: float = 0.7,
        min_eos_p: float = 0.05
    ) -> List[np.ndarray]:
        return [
            self.generate(text, speaker, temperature)
            for text in texts
        ]
    
    def speak_with_emotion(
        self,
        text: str,
        emotion: Literal["happy", "sad", "angry", "surprised", "neutral"] = "neutral",
        speaker: Optional[str] = None,
        blocking: bool = True
    ):
        emotion_markers = {
            "happy": "[laughs] ",
            "sad": "[sighs] ",
            "angry": "... ",
            "surprised": "! ",
            "neutral": ""
        }
        
        modified_text = emotion_markers.get(emotion, "") + text
        
        self.speak(modified_text, speaker, blocking=blocking)
    
    def is_playing(self) -> bool:
        return self._playing
    
    def wait_until_done(self):
        if self._play_thread and self._play_thread.is_alive():
            self._play_thread.join()
    
    def stop(self):
        self._playing = False
    
    def cleanup(self):
        self.audio_player.terminate()
    
    @staticmethod
    def get_available_speakers() -> List[str]:
        speakers = [
            "v2/en_speaker_0",
            "v2/en_speaker_1",
            "v2/en_speaker_2",
            "v2/en_speaker_3",
            "v2/en_speaker_4",
            "v2/en_speaker_5",
            "v2/en_speaker_6",
            "v2/en_speaker_7",
            "v2/en_speaker_8",
            "v2/en_speaker_9",
        ]
        return speakers
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.cleanup()


if __name__ == "__main__":
    
    import sys 
    import torch 
    import platform 
    has_gpu = torch.cuda.is_available() 
    has_mps = getattr(torch, 'has_mps', False) 
    
    print(f"Python Platform: {platform.platform()}")
    print(f"PyTorch Version: {torch.__version__}")
    print(f"CUDA Support: {has_gpu}")
    print(f"MPS Support: {has_mps}")
    
    tts = TextToSpeech()
    
    print("Available speakers:", TextToSpeech.get_available_speakers())
    
    print("Generating speech...")
    tts.speak("Hello! This is a test of the Bark text-to-speech system.")
    
    print("Generating with emotion...")
    tts.speak_with_emotion("I'm so excited to be working!", emotion="happy")
    
    print("Saving to file...")
    output_file = tts.save_to_file(
        "This audio has been saved to a file.",
        "test_output.wav"
    )
    print(f"Audio saved to: {output_file}")
    
    tts.cleanup()