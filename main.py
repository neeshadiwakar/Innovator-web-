from fastapi import FastAPI
from app.api import routes_encode, routes_decode, routes_transcribe

# Initialize FastAPI app
app = FastAPI(title="Video Steganography API")

# Register routes with prefixes and tags
app.include_router(routes_encode.router, prefix="/video", tags=["Encode"])
app.include_router(routes_decode.router, prefix="/video", tags=["Decode"])
app.include_router(routes_transcribe.router, prefix="/video", tags=["Transcribe"])

@app.get("/")
def root():
    return {"message": "Video Steganography API is running"}
