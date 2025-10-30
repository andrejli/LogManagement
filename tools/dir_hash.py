import hashlib
import json
import os
from datetime import datetime

def calculate_dir_hash(directory, exclude=None, algo="sha256"):
    """
    Calculate a single hash for log_Management.py and all .py files in tools and tests directories.
    Returns the hex digest string.
    """
    if exclude is None:
        exclude = set()
    h = hashlib.new(algo)
    # Always include log_Management.py
    files_to_hash = [os.path.join(directory, "log_Management.py")]
    # Add all .py files in tools and tests
    for subdir in ["tools", "tests"]:
        subdir_path = os.path.join(directory, subdir)
        if os.path.isdir(subdir_path):
            for fname in sorted(os.listdir(subdir_path)):
                if fname.endswith(".py"):
                    files_to_hash.append(os.path.join(subdir_path, fname))
    for fpath in files_to_hash:
        relpath = os.path.relpath(fpath, directory)
        if relpath in exclude or any(relpath.startswith(e) for e in exclude):
            continue
        with open(fpath, "rb") as f:
            while True:
                chunk = f.read(8192)
                if not chunk:
                    break
                h.update(chunk)
    return h.hexdigest()

def write_dir_hash(directory, output_file="dir_hash.json", exclude=None, algo="sha256"):
    """
    Calculates and writes the hash for the directory to a JSON file with timestamp.
    """
    hash_val = calculate_dir_hash(directory, exclude=exclude, algo=algo)
    now = datetime.now().isoformat()
    data = {
        "directory": os.path.abspath(directory),
        "hash": hash_val,
        "algorithm": algo,
        "timestamp": now,
        "exclude": list(exclude) if exclude else []
    }
    with open(os.path.join(directory, output_file), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Directory hash written to {output_file}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Calculate SHA256 hash for a directory.")
    parser.add_argument("-d", "--dir", default=".", help="Directory to hash (default: current directory)")
    parser.add_argument("-o", "--output", default="dir_hash.json", help="Output JSON file name (default: dir_hash.json)")
    parser.add_argument("-e", "--exclude", nargs="*", default=[], help="Files or folders to exclude (relative paths)")
    parser.add_argument("-a", "--algo", default="sha256", help="Hash algorithm (default: sha256)")
    args = parser.parse_args()
    write_dir_hash(args.dir, args.output, set(args.exclude), args.algo)
