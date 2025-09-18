import whisper

# Load Whisper model (base or small for speed)
model = whisper.load_model("base")

def transcribe_audio(video_path: str) -> str:
    """
    Extracts audio from video and generates transcript.
    """
    try:
        # Run Whisper directly on video (it extracts audio internally)
        result = model.transcribe(video_path)
        return result.get("text", "")
    except Exception as e:
        return f"Error during transcription: {str(e)}"
