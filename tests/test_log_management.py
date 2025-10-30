import os
import json
import sys
import types
import tempfile
import shutil
import pytest

# Patch ntp_sync to always return True for tests
from tools import ntp_sync
ntp_sync.check_ntp_sync = lambda *a, **kw: True

import log_Management as lm

def test_extract_event_logs_returns_dict():
    # Only test structure, not actual Windows logs
    result = lm.extract_event_logs(log_types=["Application"], filter_today=False, filter_lasthour=False)
    assert isinstance(result, dict)
    assert "Application" in result
    assert isinstance(result["Application"], list)


def test_save_events_to_json_per_logtype(tmp_path):
    # Prepare fake log_events
    log_events = {
        "TestLog": [
            {"LogType": "TestLog", "EventID": 1, "TimeGenerated": "2025-09-25T00:00:00", "SourceName": "Test", "EventType": 1, "ComputerName": "PC", "Message": ["msg"], "RawData": "", "Category": 0, "RecordNumber": 1}
        ]
    }
    output_prefix = str(tmp_path / "testlogs")
    lm.save_events_to_json_per_logtype(log_events, output_prefix)
    out_file = tmp_path / "testlogs_TestLog.json"
    assert out_file.exists()
    with open(out_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, list)
    assert data[0]["LogType"] == "TestLog"


def test_main_runs(monkeypatch, tmp_path):
    # Patch sys.argv and output
    test_log = {
        "TestLog": [
            {"LogType": "TestLog", "EventID": 1, "TimeGenerated": "2025-09-25T00:00:00", "SourceName": "Test", "EventType": 1, "ComputerName": "PC", "Message": ["msg"], "RawData": "", "Category": 0, "RecordNumber": 1}
        ]
    }
    monkeypatch.setattr(lm, "extract_event_logs", lambda *a, **kw: test_log)
    monkeypatch.setattr(lm, "save_events_to_json_per_logtype", lambda logs, prefix: None)
    monkeypatch.setattr(lm.hash_json, "hash_json_files_in_dir", lambda d: None)
    monkeypatch.setattr(sys, "argv", ["log_Management.py", "-o", str(tmp_path / "testout.json"), "-l", "TestLog"])
    lm.main()  # Should run without error
