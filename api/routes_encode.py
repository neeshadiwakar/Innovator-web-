from fastapi import APIRouter, UploadFile, Form, HTTPException, status
import shutil
import os
from app.services.encoder import encode_message

router = APIRouter()

@router.post("/encode/", status_code=status.HTTP_200_OK)
async def encode_video(file: UploadFile, message: str = Form(...)):
    """
    Upload video + message → returns path of stego video.
    """
    temp_dir = "temp"
    temp_path = os.path.join(temp_dir, file.filename)

    try:
        # Ensure temp directory exists
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
            print(f"[INFO] Directory created: {temp_dir}")
        else:
            print(f"[INFO] Directory exists: {temp_dir}")

        # Save uploaded video to temp directory
        print(f"[INFO] Saving uploaded video to: {temp_path}")
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"[INFO] Video saved successfully: {temp_path}")

        # Log the secret message being encoded
        print(f"[INFO] Encoding secret message: {message}")

        # Encode message into video
        print("[INFO] Starting encoding process...")
        encoded_path = encode_message(temp_path, message)
        
        if not encoded_path:
            print("[WARN] Encoding function returned None or empty path.")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Encoding failed"
            )
        
        print(f"[INFO] Encoding completed successfully. Encoded file: {encoded_path}")
        return {"encoded_video": encoded_path}

    except HTTPException:
        # Re-raise HTTP exceptions so FastAPI can handle them properly
        raise
    except Exception as e:
        print(f"[ERROR] Unexpected error during encoding: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while encoding the video"
        )
    finally:
        # Optional: clean up original uploaded file if necessary
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                print(f"[INFO] Temporary uploaded file removed: {temp_path}")
        except Exception as cleanup_err:
            print(f"[ERROR] Failed to remove temporary file: {str(cleanup_err)}")
