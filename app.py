import argparse
import sys
from organizer import organize_folder

def main():
    parser = argparse.ArgumentParser(description="Smart Desktop Media Organizer CLI")
    parser.add_argument("folder", help="Path to the folder to organize")
    parser.add_argument("--threshold", type=float, default=0.6, help="Confidence threshold (default: 0.6)")
    
    args = parser.parse_args()
    
    print(f"📂 Organizing folder: {args.folder}")
    result = organize_folder(args.folder, confidence_threshold=args.threshold)
    
    if result['status'] == 'success':
        print("\n✅ Organization Complete!")
        print(f"Scanned: {result['stats']['scanned']}")
        print(f"Moved:   {result['stats']['moved']}")
        print(f"Skipped: {result['stats']['skipped']}")
        print(f"Errors:  {result['stats']['errors']}")
    else:
        print(f"\n❌ Error: {result['message']}")
        sys.exit(1)

if __name__ == "__main__":
    main()
