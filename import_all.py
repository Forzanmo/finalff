import os
import face_recognition
import chromadb
from PIL import Image
import numpy as np

# ── Configuration ───────────────────────────────────────────────────────────

DB_DIR = r"C:\Users\smakr\Downloads\hacathon\backend\sentinel_db"
IMAGE_STORE = r"C:\Users\smakr\Downloads\hacathon\backend\identities"
BASE_DIR = r"C:\Users\smakr\Downloads\hacathon"

if not os.path.exists(IMAGE_STORE):
    os.makedirs(IMAGE_STORE)

client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_or_create_collection(name="sentinel_faces")

STUDENTS = [
    {"name": "Sameh", "folder": "sameh1", "uid": "SMH-01"},
    {"name": "Rocky", "folder": "ROCKY",  "uid": "ROCKY-01"},
    {"name": "Anas",  "folder": "Anas",   "uid": "232877"}
]

def import_bulk():
    print("[Sentinel] Bulk Import Started...")
    
    for student in STUDENTS:
        name = student["name"]
        folder = os.path.join(BASE_DIR, student["folder"])
        uid = student["uid"]
        
        if not os.path.exists(folder):
            print(f"[SKIP] Folder not found: {folder}")
            continue
            
        files = [f for f in os.listdir(folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print(f"[Sentinel] Processing {name} ({len(files)} photos)...")
        
        success_count = 0
        for i, filename in enumerate(files):
            filepath = os.path.join(folder, filename)
            try:
                image = face_recognition.load_image_file(filepath)
                encodings = face_recognition.face_encodings(image)
                
                if not encodings:
                    continue
                
                internal_id = f"{uid}_angle_{i}"
                collection.add(
                    ids=[internal_id],
                    embeddings=[encodings[0].tolist()],
                    metadatas=[{
                        "uid": uid,
                        "name": name,
                        "role": "Student",
                        "source": "bulk_import"
                    }]
                )
                
                # Save primary image for UI
                if success_count == 0:
                    dest_path = os.path.join(IMAGE_STORE, f"{uid}.jpg")
                    with Image.open(filepath) as img:
                        img.convert("RGB").save(dest_path, "JPEG")
                
                success_count += 1
            except Exception as e:
                print(f"  [ERR] {filename}: {e}")
                
        print(f"  [OK] Successfully imported {success_count} vectors for {name} (UID: {uid})")

    print("\n[Sentinel] Bulk Import Complete.")

if __name__ == "__main__":
    import_bulk()
