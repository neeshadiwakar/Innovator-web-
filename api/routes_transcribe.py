from fastapi import APIRouter, UploadFile, HTTPException, status
import os
import shutil
import whisper
import imageio_ffmpeg

router = APIRouter()

# Load Whisper model once at startup for efficiency
model = whisper.load_model("base")

def transcribe_audio(video_path: str) -> str:
    """
    Extracts audio from video and generates transcript using Whisper.
    Uses imageio-ffmpeg's ffmpeg binary path to ensure ffmpeg availability.
    """
    try:
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        print(f"[INFO] Using ffmpeg binary at: {ffmpeg_path}")

        # Whisper uses ffmpeg internally; set environment variable so it's found
        os.environ["FFMPEG_BINARY"] = ffmpeg_path

        # Run Whisper on video, it extracts audio internally using ffmpeg
        result = model.transcribe(video_path)
        return result.get("text", "")
    except Exception as e:
        return f"Error during transcription: {str(e)}"

@router.post("/transcribe", status_code=status.HTTP_200_OK)
async def transcribe_video(file: UploadFile):
    """
    Upload video → returns transcript of audio.
    """
    temp_dir = "temp"
    temp_path = os.path.join(temp_dir, file.filename)

    try:
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
            print(f"[INFO] Directory created: {temp_dir}")
        else:
            print(f"[INFO] Directory exists: {temp_dir}")

        print(f"[INFO] Saving uploaded file to: {temp_path}")
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"[INFO] File saved. Exists: {os.path.exists(temp_path)}")

        print("[INFO] Calling transcribe_audio...")
        transcript = transcribe_audio(temp_path)
        print(f"[INFO] Transcription result: {transcript}")

        if not transcript or transcript.startswith("Error during transcription:"):
            print("[WARN] Could not generate transcript or transcription error")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=transcript if transcript else "Could not generate transcript",
            )

        return {"transcript": transcript}

    except HTTPException:
        raise 
    except Exception as e:
        print(f"[ERROR] Error processing video: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while processing the video",
        )
    finally:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                print(f"[INFO] Temporary file removed: {temp_path}")
        except Exception as cleanup_err:
            print(f"[ERROR] Failed to remove temporary file: {str(cleanup_err)}")
