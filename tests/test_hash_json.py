import os
import json
from tools import hash_json

def test_calculate_file_hash(tmp_path):
    # Create a test file
    test_file = tmp_path / "test.json"
    test_file.write_text('{"a": 1}')
    # Calculate hash
    hash_val = hash_json.calculate_file_hash(str(test_file))
    assert isinstance(hash_val, str)
    assert len(hash_val) == 64  # sha256

def test_hash_json_files_in_dir(tmp_path):
    # Create test files
    f1 = tmp_path / "a.json"
    f2 = tmp_path / "b.json"
    f1.write_text('{"x": 1}')
    f2.write_text('{"y": 2}')
    # Run hash
    hash_json.hash_json_files_in_dir(str(tmp_path), output_file="hashes.json")
    # Check output
    hashes_path = tmp_path / "hashes.json"
    assert hashes_path.exists()
    with open(hashes_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, list)
    assert len(data) == 2
    for entry in data:
        assert "filename" in entry
        assert "hash" in entry
        assert "timestamp" in entry
