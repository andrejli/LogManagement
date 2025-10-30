
import win32evtlog
import json
from datetime import datetime
import argparse
import sys
import os
from tools import ntp_sync
from tools import hash_json
from tools import dir_hash


def extract_event_logs(log_types=None, filter_today=False, filter_lasthour=False):
    """
    Extracts Windows Event Logs for the specified log types.
    Optionally filters events to only today or last hour.
    Returns a dict of log_type -> list of event dictionaries.
    """
    if log_types is None:
        log_types = [
            "Application",
            "Security",
            "System",
            "Setup",
            "ForwardedEvents"
        ]

    now = datetime.now()
    today_start = datetime(now.year, now.month, now.day)
    last_hour = now.timestamp() - 3600

    log_events = {}
    for log_type in log_types:
        log_events[log_type] = []
        try:
            print(f"Extracting logs from: {log_type}")
            hand = win32evtlog.OpenEventLog(None, log_type)
            flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ
            total_events = 0
            filtered_events = 0
            while True:
                events = win32evtlog.ReadEventLog(hand, flags, 0)
                if not events:
                    break
                for event in events:
                    event_time = event.TimeGenerated
                    # Filtering logic
                    if filter_today and event_time < today_start:
                        continue
                    if filter_lasthour and event_time.timestamp() < last_hour:
                        continue
                    event_data = {
                        "LogType": log_type,
                        "EventID": event.EventID,
                        "TimeGenerated": datetime.fromtimestamp(event_time.timestamp()).isoformat(),
                        "SourceName": event.SourceName,
                        "EventType": event.EventType,
                        "ComputerName": event.ComputerName,
                        "Message": event.StringInserts,
                        "RawData": str(event.Data),
                        "Category": event.EventCategory,
                        "RecordNumber": event.RecordNumber
                    }
                    log_events[log_type].append(event_data)
                    filtered_events += 1
                    total_events += 1
            print(f"Extracted {total_events} events from {log_type}, {filtered_events} matched filter")
            win32evtlog.CloseEventLog(hand)
        except Exception as e:
            print(f"Error reading {log_type}: {e}", file=sys.stderr)
    return log_events

def save_events_to_json_per_logtype(log_events, output_prefix):
    """
    Saves each log type's events to a separate JSON file.
    """
    from datetime import datetime
    timestamp = datetime.now().strftime("%y%m%d_%H_%M")
    for log_type, events in log_events.items():
        filename = f"{timestamp}_{output_prefix}_{log_type}.json"
        outdir = os.path.dirname(filename)
        if not outdir:
            outdir = "."
        abs_filename = os.path.abspath(filename)
        if outdir and not os.path.exists(outdir):
            try:
                os.makedirs(outdir, exist_ok=True)
            except Exception as e:
                print(f"Error creating directory {outdir}: {e}", file=sys.stderr)
                continue
        try:
            print(f"Writing to: {abs_filename}")
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(events, f, indent=4, ensure_ascii=False)
            print(f"Saved {len(events)} events to {filename}")
        except Exception as e:
            print(f"Error saving to {filename}: {e}", file=sys.stderr)
    return timestamp  # Return timestamp for use in hash file

def parse_args():
    parser = argparse.ArgumentParser(description="Extract Windows Event Logs to JSON.")
    parser.add_argument(
        "-o", "--output", default="event_logs.json",
        help="Output JSON file name (default: event_logs.json)"
    )
    parser.add_argument(
        "-l", "--logs", nargs="*", default=None,
        help="List of log types to extract (default: all standard logs)"
    )
    parser.add_argument(
        "--today", action="store_true",
        help="Only include events from today"
    )
    parser.add_argument(
        "--lasthour", action="store_true",
        help="Only include events from the last hour"
    )
    parser.add_argument(
        "--ntp", default=None, help="NTP server to check or sync with before extracting logs"
    )
    parser.add_argument(
        "--ntp-sync", action="store_true", help="Force NTP synchronization before extracting logs (requires admin)"
    )
    parser.add_argument(
        "--ntp-check", action="store_true", help="Check NTP synchronization before extracting logs"
    )
    return parser.parse_args()

def main():
    # Directory integrity check (alarm only)
    security_dir = os.path.join(os.path.dirname(__file__), "security")
    dir_hash_file = os.path.join(security_dir, "dir_hash.json")
    if os.path.exists(dir_hash_file):
        try:
            with open(dir_hash_file, "r", encoding="utf-8") as f:
                ref = json.load(f)
            expected_hash = ref["hash"]
            exclude = set(ref.get("exclude", []))
            actual_hash = dir_hash.calculate_dir_hash(".", exclude=exclude)
            if actual_hash != expected_hash:
                print("ALARM: Directory integrity check FAILED! Hash mismatch.", file=sys.stderr)
            else:
                print("Directory integrity verified.")
        except Exception as e:
            print(f"ALARM: Directory integrity check error: {e}", file=sys.stderr)
    else:
        print("Warning: No reference dir_hash.json found in security folder. Skipping integrity check.", file=sys.stderr)
    args = parse_args()
    ntp_servers = ["pool.ntp.org", "time.windows.com", "time.nist.gov"]
    ntp_ok = False
    for ntp_server in ntp_servers:
        print(f"Checking NTP sync with {ntp_server} before log extraction...")
        if ntp_sync.check_ntp_sync(ntp_server):
            ntp_ok = True
            break
    if not ntp_ok:
        print("Warning: NTP sync check failed for all servers. Proceeding with log extraction anyway.", file=sys.stderr)
    log_events = extract_event_logs(
        log_types=args.logs,
        filter_today=args.today,
        filter_lasthour=args.lasthour
    )
    output_prefix = args.output.rsplit('.', 1)[0] if '.' in args.output else args.output
    timestamp = save_events_to_json_per_logtype(log_events, output_prefix)
    # Calculate hashes for all .json files in the output directory
    output_dir = os.path.dirname(output_prefix) if os.path.dirname(output_prefix) else "."
    hash_filename = f"{timestamp}_hashes.json"
    print(f"Calculating hashes for all .json files in {output_dir}, output: {hash_filename} ...")
    hash_json.hash_json_files_in_dir(output_dir, output_file=hash_filename)

if __name__ == "__main__":
    main()

