"""
Sentinel Wipe Script – Clear All Data (Identities, Logs, Vectors)
"""

import os
import shutil
import chromadb

# ── Configuration ───────────────────────────────────────────────────────────

DB_DIR = r"C:\Users\smakr\Downloads\hacathon\backend\sentinel_db"
IMAGE_STORE = r"C:\Users\smakr\Downloads\hacathon\backend\identities"
OLD_JSON = r"C:\Users\smakr\Downloads\hacathon\backend\face_database.json"
OLD_JSON_BAK = r"C:\Users\smakr\Downloads\hacathon\backend\face_database.json.bak"

def wipe_backend():
    print("[Sentinel] Wiping Backend Data...")
    
    # 1. Clear ChromaDB
    if os.path.exists(DB_DIR):
        try:
            shutil.rmtree(DB_DIR)
            print(f"[OK] Deleted Vector DB folder: {DB_DIR}")
        except Exception as e:
            print(f"[ERR] Could not delete {DB_DIR}: {e}")

    # 2. Clear Identity Photos
    if os.path.exists(IMAGE_STORE):
        try:
            shutil.rmtree(IMAGE_STORE)
            print(f"[OK] Deleted Identity Photos: {IMAGE_STORE}")
        except Exception as e:
            print(f"[ERR] Could not delete {IMAGE_STORE}: {e}")

    # 3. Clear Old JSON files
    for f in [OLD_JSON, OLD_JSON_BAK]:
        if os.path.exists(f):
            os.remove(f)
            print(f"[OK] Deleted legacy file: {f}")

    print("\n[Sentinel] Backend Wipe Complete.")

if __name__ == "__main__":
    confirm = input("ARE YOU SURE? This will delete all enrolled students and face vectors! (y/n): ")
    if confirm.lower() == 'y':
        wipe_backend()
    else:
        print("Cancelled.")
