"""
Automated Dataset Downloader
Downloads images for each category from the internet using icrawler.
"""
import os
import shutil
from icrawler.builtin import BingImageCrawler

# ─────────────────────────────────────────────
# Configuration
# ─────────────────────────────────────────────
CATEGORIES = {
    "documents": [
        "office document file paper",
        "pdf file document scan",
        "office word excel spreadsheet document"
    ],
    "memes": [
        "funny internet meme image",
        "popular meme template",
        "viral meme funny reaction"
    ],
    "personal": [
        "personal selfie portrait photo",
        "people family photo casual",
        "friends outdoor personal photograph"
    ],
    "screenshots": [
        "computer screen screenshot desktop",
        "phone screen capture screenshot",
        "windows desktop screenshot interface"
    ]
}

TARGET_PER_QUERY = 70   # 3 queries × 70 = ~210 per category
TRAIN_DIR = "dataset/train"
VAL_DIR   = "dataset/val"
VAL_SPLIT = 0.15        # 15% of images go to val

def download_category(category, queries, target_dir):
    """Download images for a category using multiple search queries."""
    temp_dir = f"_temp_{category}"
    os.makedirs(temp_dir, exist_ok=True)

    total_downloaded = 0
    for i, query in enumerate(queries):
        print(f"  [{i+1}/{len(queries)}] Searching: '{query}'")
        try:
            crawler = BingImageCrawler(
                storage={"root_dir": temp_dir},
                feeder_threads=2,
                parser_threads=2,
                downloader_threads=4
            )
            crawler.crawl(
                keyword=query,
                max_num=TARGET_PER_QUERY,
                min_size=(100, 100),
                file_idx_offset="auto"
            )
        except Exception as e:
            print(f"  ⚠️  Query failed: {e}")

    # Count what we got
    files = [f for f in os.listdir(temp_dir) if f.lower().endswith(('.jpg','.jpeg','.png','.webp'))]
    total_downloaded = len(files)
    print(f"  ✅ Downloaded {total_downloaded} files for '{category}'")
    return temp_dir, files

def split_and_move(temp_dir, files, category):
    """Split downloaded images into train and val."""
    train_cat = os.path.join(TRAIN_DIR, category)
    val_cat   = os.path.join(VAL_DIR, category)
    os.makedirs(train_cat, exist_ok=True)
    os.makedirs(val_cat, exist_ok=True)

    # Count existing files to avoid overwriting
    existing_train = len(os.listdir(train_cat))
    existing_val   = len(os.listdir(val_cat))

    split_point = max(1, int(len(files) * (1 - VAL_SPLIT)))

    for idx, fname in enumerate(files):
        src = os.path.join(temp_dir, fname)
        ext = os.path.splitext(fname)[1].lower() or ".jpg"

        if idx < split_point:
            dst_name = f"dl_{existing_train + idx:04d}{ext}"
            dst = os.path.join(train_cat, dst_name)
        else:
            val_idx = idx - split_point
            dst_name = f"dl_{existing_val + val_idx:04d}{ext}"
            dst = os.path.join(val_cat, dst_name)

        try:
            shutil.move(src, dst)
        except Exception:
            pass

    # Cleanup temp
    shutil.rmtree(temp_dir, ignore_errors=True)
    train_count = len([f for f in os.listdir(train_cat) if not f.startswith('.')])
    val_count   = len([f for f in os.listdir(val_cat)   if not f.startswith('.')])
    print(f"  📁 {category}: train={train_count}, val={val_count}")

def main():
    print("=" * 55)
    print("  Smart Media Organizer — Dataset Downloader")
    print("=" * 55)

    for category, queries in CATEGORIES.items():
        print(f"\n📥 Category: {category.upper()}")
        temp_dir, files = download_category(category, queries, TRAIN_DIR)
        split_and_move(temp_dir, files, category)

    # Final summary
    print("\n" + "=" * 55)
    print("📊 FINAL DATASET SUMMARY:")
    for split in ["train", "val"]:
        split_path = os.path.join("dataset", split)
        for cat in CATEGORIES.keys():
            cat_path = os.path.join(split_path, cat)
            if os.path.isdir(cat_path):
                count = len([f for f in os.listdir(cat_path) if not f.startswith('.')])
                bar = "█" * (count // 5)
                print(f"  {split}/{cat:<15} {count:>4} images  {bar}")
    print("=" * 55)
    print("✅ Download complete! Now run: python train_model.py")

if __name__ == "__main__":
    main()
