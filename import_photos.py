"""
Sentinel Import Script – Add Photos from sameh1 Folder to Vector DB
"""

import os
import face_recognition
import numpy as np
import chromadb
from PIL import Image

# ── Configuration ───────────────────────────────────────────────────────────

SOURCE_DIR = r"C:\Users\smakr\Downloads\hacathon\sameh1"
DB_DIR = r"C:\Users\smakr\Downloads\hacathon\backend\sentinel_db"
IMAGE_STORE = r"C:\Users\smakr\Downloads\hacathon\backend\identities"

# Initialize Chroma
client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_or_create_collection(name="sentinel_faces")

def import_photos():
    files = [f for f in os.listdir(SOURCE_DIR) if f.lower().endswith(('.jpeg', '.jpg', '.png'))]
    print(f"[Sentinel] Found {len(files)} photos for 'Sameh'")

    success_count = 0
    # Use a single common UID/Name
    common_uid = "SMH-01"
    common_name = "Sameh"
    common_role = "Student"

    for i, filename in enumerate(files):
        filepath = os.path.join(SOURCE_DIR, filename)
        
        try:
            image = face_recognition.load_image_file(filepath)
            encodings = face_recognition.face_encodings(image)
            
            if not encodings:
                print(f"[WARN] No face found in {filename}. Skipping.")
                continue
            
            # ChromaDB needs a UNIQUE ID per vector, but they can share the SAME metadata
            internal_id = f"{common_uid}_{i}"
            
            # 3. Add to ChromaDB
            collection.add(
                ids=[internal_id],
                embeddings=[encodings[0].tolist()],
                metadatas=[{
                    "uid": common_uid,
                    "name": common_name,
                    "role": common_role,
                    "source": "bulk_import_sameh_multi_angle"
                }]
            )
            
            # 4. Copy (only the first one) to Identity Store for the UI
            if i == 0:
                dest_path = os.path.join(IMAGE_STORE, f"{common_uid}.jpg")
                with Image.open(filepath) as img:
                    img.convert("RGB").save(dest_path, "JPEG")
            
            success_count += 1
            if i % 5 == 0:
               print(f"[PROGRESS] Embedded {i+1}/{len(files)} angles...")
                
        except Exception as e:
            print(f"[ERR] Error processing {filename}: {e}")

    print(f"\n[Sentinel] Bulk Import Complete!")
    print(f"Total: {len(files)} | Success: {success_count} (All mapped to: {common_name})")

    print(f"\n[Sentinel] Bulk Import Complete!")
    print(f"Total: {len(files)} | Success: {success_count} | Skipped: {len(files) - success_count}")

if __name__ == "__main__":
    if not os.path.exists(IMAGE_STORE):
        os.makedirs(IMAGE_STORE)
    import_photos()
