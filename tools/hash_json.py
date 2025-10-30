import hashlib
import json
import os
from datetime import datetime

def calculate_file_hash(filepath, algo="sha256"):
    """
    Calculate the hash of a file using the specified algorithm (default: sha256).
    Returns the hex digest string.
    """
    h = hashlib.new(algo)
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def hash_json_files_in_dir(directory, output_file="hashes.json", algo="sha256"):
    """
    Calculates hashes for all .json files in the given directory (except the output file itself),
    and writes a JSON file with filename, hash, and timestamp.
    """
    results = []
    now = datetime.now().isoformat()
    for fname in os.listdir(directory):
        if fname.endswith(".json") and fname != output_file:
            fpath = os.path.join(directory, fname)
            file_hash = calculate_file_hash(fpath, algo)
            results.append({
                "filename": fname,
                "hash": file_hash,
                "algorithm": algo,
                "timestamp": now
            })
    with open(os.path.join(directory, output_file), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)
    print(f"Hashes written to {output_file}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Calculate hashes for all .json files in a directory.")
    parser.add_argument("-d", "--dir", default=".", help="Directory to scan for .json files (default: current directory)")
    parser.add_argument("-o", "--output", default="hashes.json", help="Output JSON file name (default: hashes.json)")
    parser.add_argument("-a", "--algo", default="sha256", help="Hash algorithm (default: sha256)")
    args = parser.parse_args()
    hash_json_files_in_dir(args.dir, args.output, args.algo)
