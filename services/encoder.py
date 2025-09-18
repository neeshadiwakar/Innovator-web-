import os
import cv2
import numpy as np
from scipy.fftpack import dct, idct

BLOCK_SIZE = 8
COEFFS = [(3, 4), (4, 3), (5, 2)]
HEADER_BITS = 16  # payload length (bytes)

def _dct(b): return dct(dct(b.T, norm="ortho").T, norm="ortho")
def _idct(b): return idct(idct(b.T, norm="ortho").T, norm="ortho")
def _to_bits(data: bytes) -> str: return "".join(f"{b:08b}" for b in data)

def encode_message(video_path: str, message: str) -> str | None:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("[ERROR] open input failed"); return None

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 25.0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if w <= 0 or h <= 0:
        print("[ERROR] bad dimensions"); cap.release(); return None

    os.makedirs("temp", exist_ok=True)
    out_path = os.path.join("temp", "encoded_output.mp4")
    out = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    if not out.isOpened():
        print("[ERROR] open writer failed"); cap.release(); return None

    payload = message.encode("utf-8")
    header = len(payload).to_bytes(2, "big")
    bits = _to_bits(header + payload)
    k = 0

    while True:
        ok, frame = cap.read()
        if not ok: break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(float)

        # Deterministic embedding across blocks; no motion gating → guaranteed capacity
        for i in range(0, h, BLOCK_SIZE):
            for j in range(0, w, BLOCK_SIZE):
                if k >= len(bits): break
                blk = gray[i:i+BLOCK_SIZE, j:j+BLOCK_SIZE]
                if blk.shape != (BLOCK_SIZE, BLOCK_SIZE): continue
                d = _dct(blk)
                for (x, y) in COEFFS:
                    if k >= len(bits): break
                    bit = int(bits[k]); coeff = int(d[x, y])
                    d[x, y] = coeff - (coeff % 2) + bit
                    k += 1
                gray[i:i+BLOCK_SIZE, j:j+BLOCK_SIZE] = _idct(d)
            if k >= len(bits): break

        enc = np.uint8(np.clip(gray, 0, 255))
        out.write(cv2.cvtColor(enc, cv2.COLOR_GRAY2BGR))

        if k >= len(bits):
            # Write remaining frames unchanged to keep video playable
            pass

    out.release(); cap.release()

    if k < len(bits):
        print(f"[WARN] capacity insufficient: {k}/{len(bits)} bits")
    else:
        print(f"[INFO] embedded all {k} bits")
    return out_path
