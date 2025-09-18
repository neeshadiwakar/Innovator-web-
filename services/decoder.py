import cv2
import numpy as np

BLOCK_SIZE = 8
COEFFS = [(3, 4), (4, 3), (5, 2)]
HEADER_BITS = 16

def decode_message(video_path: str) -> str | None:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("[ERROR] open video failed"); return None

    bits = []
    total_needed = None
    try:
        while True:
            ok, frame = cap.read()
            if not ok: break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            h, w = gray.shape

            for i in range(0, h, BLOCK_SIZE):
                for j in range(0, w, BLOCK_SIZE):
                    blk = gray[i:i+BLOCK_SIZE, j:j+BLOCK_SIZE]
                    if blk.shape != (BLOCK_SIZE, BLOCK_SIZE): continue
                    d = cv2.dct(np.float32(blk))
                    for (x, y) in COEFFS:
                        bits.append(int(d[x, y]) & 1)
                        if total_needed is None and len(bits) == HEADER_BITS:
                            payload_len = int("".join(map(str, bits[:HEADER_BITS])), 2)
                            total_needed = HEADER_BITS + payload_len * 8
                            print(f"[INFO] header={payload_len} bytes → total={total_needed} bits")
                        if total_needed is not None and len(bits) >= total_needed:
                            payload_bits = bits[HEADER_BITS:total_needed]
                            out = bytearray()
                            for k in range(0, len(payload_bits), 8):
                                out.append(int("".join(map(str, payload_bits[k:k+8])), 2))
                            try:
                                msg = out.decode("utf-8")
                                print(f"[INFO] decoded: {msg}")
                                return msg
                            except UnicodeDecodeError:
                                print("[ERROR] utf-8 decode failed")
                                return None
    finally:
        cap.release()

    print("[WARN] not enough bits read"); return None
