import os
import shutil
import time
from config import CATEGORIES, MODEL_PATH
from classifier import ImageClassifier

# Supported extensions
VALID_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}

def organize_folder(folder_path, confidence_threshold=0.5, dry_run=False):
    if not os.path.exists(folder_path):
        return {"status": "error", "message": "Folder does not exist."}

    classifier = ImageClassifier()
    if not classifier.model:
        return {"status": "error", "message": "Model failed to load."}

    stats = {"scanned": 0, "moved": 0, "skipped": 0, "errors": 0}
    details = {}  # Track counts per category
    history = []  # List of dicts: {'File': filename, 'Target': label}
    
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        
        # Skip directories
        if os.path.isdir(file_path):
            continue
            
        # Check extension
        ext = os.path.splitext(filename)[1].lower()
        if ext not in VALID_EXTENSIONS:
            stats["skipped"] += 1
            continue

        stats["scanned"] += 1
        
        try:
            label, confidence = classifier.predict(file_path)
            
            if label and confidence >= confidence_threshold:
                # Track category counts
                details[label] = details.get(label, 0) + 1
                history.append({"File": filename, "Category": label})
                
                if not dry_run:
                    target_dir = os.path.join(folder_path, label)
                    os.makedirs(target_dir, exist_ok=True)
                    
                    target_path = os.path.join(target_dir, filename)
                    
                    # Handle duplicate filename
                    if os.path.exists(target_path):
                        base, extension = os.path.splitext(filename)
                        timestamp = int(time.time())
                        new_filename = f"{base}_{timestamp}{extension}"
                        target_path = os.path.join(target_dir, new_filename)
                    
                    shutil.move(file_path, target_path)
                
                stats["moved"] += 1
            else:
                stats["skipped"] += 1
                
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            stats["errors"] += 1
            
    return {"status": "success", "stats": stats, "details": details, "history": history}
