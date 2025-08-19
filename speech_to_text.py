# Base dependencies
# -----------------
import os
from typing import Optional
import tempfile

# 3rd-party dependencies
# -------------------
import whisper


class SpeechToText:
    def __init__(self, model_name="base.en"):
        """

        Args:
            model_name (str, optional): _description_. Defaults to "base.en".
        """
        print(f"Loading Whisper model '{model_name}'... (this may take a moment)")
        self.model = whisper.load_model(model_name)
        print("Model loaded successfully!")
    
    def transcribe(self, audio_data: bytes) -> Optional[str]:
        """ Transcribe audio data to text using Whisper model.

        Args:
            audio_data (bytes): Audio data in bytes format.

        Returns:
            Optional[str]: Transcribed text or None if transcription fails.
        """
        if not audio_data:
            return None
        
        # Save audio data to temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_path = temp_file.name
        
        try:
            # Transcribe using Whisper
            result = self.model.transcribe(temp_path, language="en", fp16=False)
            return result["text"].strip()
        
        except Exception as e:
            print(f"Error during transcription: {e}")
            return None
        
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.unlink(temp_path)