#!/usr/bin/env python3

# Base dependencies
# -----------------
import sys
import threading    

# Package dependencies
# ----------------------
from recorder import AudioRecorder
from speech_to_text import SpeechToText
from keyboard_listener import KeyboardListener
from text_to_speech import TextToSpeech

def main(talk: bool = False):
    print("\n" + "="*60)
    print("🎤 Echo Voice - Press and Hold Space to Record")
    print("="*60)
    print("\nInstructions:")
    print("  • Press SPACE to record audio")
    print("  • Press SPACE again to transcribe")
    print("  • Press ESC to exit")
    print("\nInitializing...\n")
    
    # Initialize components
    recorder = AudioRecorder()
    speech_to_text = SpeechToText(model_name="base")
    if talk:
        text_to_speech = TextToSpeech()
    
    # Thread-safe flag for audio processing
    processing_lock = threading.Lock()
    processing = False
    
    def on_start_recording():
        """ Callback for starting recording."""
        nonlocal processing
        with processing_lock:
            if processing:
                return
        print("\n🔴 Recording... (press space again to stop)")
        recorder.start_recording()
    
    def on_stop_recording():
        """ Callback for stopping recording and transcribing the speech to text."""
        nonlocal processing
        with processing_lock:
            if processing:
                return
            processing = True
        
        print("⏹️  Recording stopped. Transcribing...")
        audio_data = recorder.stop_recording()
        
        if audio_data:
            text = speech_to_text.transcribe(audio_data)
            if text:
                print("\n" + "-" * (text.__len__() + 15))
                print(f"\n📝 Transcription: '{text}'\n")
                print("-" * (text.__len__() + 15) + "\n")
                if talk:
                    text_to_speech.speak(text) 
            else:
                print("❌ No speech detected or transcription failed.")
        else:
            print("❌ No audio recorded.")
        
        with processing_lock:
            processing = False
        
        print("\n✅ Ready to record (press space)")
    
    # Set up keyboard listener
    listener = KeyboardListener(on_start_recording, on_stop_recording)
    
    try:
        print("\n✅ Ready! Press SPACE to start recording...\n")
        listener.start()
        
        # Keep main thread alive
        listener.listener.join()
            
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        
    finally:
        print("\nCleaning up...")
        listener.stop()
        recorder.cleanup()
        if talk:
            text_to_speech.stop()
            text_to_speech.cleanup()
        print("Goodbye! 👋\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
