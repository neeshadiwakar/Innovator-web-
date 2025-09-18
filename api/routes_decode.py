# app/api/routes_decode.py
from fastapi import APIRouter, Query, HTTPException, status
import os
from app.services.decoder import decode_message

router = APIRouter(redirect_slashes=False)
TEMP = "temp"; os.makedirs(TEMP, exist_ok=True)

@router.get("/decode", status_code=status.HTTP_200_OK)
async def decode_video(filename: str = Query(...)):
    path = os.path.join(TEMP, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found")
    try:
        msg = decode_message(path)
        print(f"[INFO] Decoded message: {msg}")
        if not msg:
            raise HTTPException(status_code=404, detail="No hidden message found")
        return {"decoded_message": msg}
    except HTTPException:
        raise
    except Exception as e:
        print("[ERROR]", e); raise HTTPException(status_code=500, detail="Internal decoding error")
