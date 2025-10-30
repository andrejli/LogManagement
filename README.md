# Log Management Utility

This script extracts Windows Event Logs and saves them as JSON files. Each log type (e.g., Application, System) is saved in a separate file for easier management and analysis.

## Features
- Extracts logs from multiple Windows Event Log types: Application, Security, System, Setup, ForwardedEvents
- Saves each log type's events in a separate JSON file (e.g., `event_logs_Application.json`)
- Optional filtering to include only events from today or the last hour
- Command-line interface for flexible usage

## Requirements
- Python 3.x
- `pywin32` package (for `win32evtlog`)
- Administrator privileges (for some log types)

Install dependencies:
```
pip install pywin32
```

## Usage

Run the script from the command line:

```
python log_Management.py [OPTIONS]
```

### Options

- `-o`, `--output <filename>`: Output file name prefix (default: `event_logs.json`). The script will use this as a prefix for each log type's file, e.g., `event_logs_Application.json`.
- `-l`, `--logs <logtype1> <logtype2> ...`: Specify which log types to extract. If omitted, all standard logs are extracted.
- `--today`: Only include events from today.
- `--lasthour`: Only include events from the last hour.

### Examples

Extract all standard logs, saving each to a separate file:
```
python log_Management.py
```

Extract only Application and System logs:
```
python log_Management.py -l Application System
```

Extract only today's events from all logs:
```
python log_Management.py --today
```

Extract only the last hour's events from Security log:
```
python log_Management.py -l Security --lasthour
```

Set a custom output file prefix:
```
python log_Management.py -o mylogs.json
```
This will create files like `mylogs_Application.json`, `mylogs_Security.json`, etc.

## Output
Each log type is saved in a separate JSON file. The files contain a list of event dictionaries with the following fields:
- `LogType`
- `EventID`
- `TimeGenerated`
- `SourceName`
- `EventType`
- `ComputerName`
- `Message`
- `RawData`
- `Category`
- `RecordNumber`

## Notes
- Some logs (e.g., Security) require administrator privileges to access.
- Large logs may take time to process and result in large JSON files.

## License
See LICENSE file for details.

## ISO 27001 Compliance Procedures

To support ISO 27001 Annex A.12.4 (Logging and monitoring) and A.16 (Information security incident management), maintain the following procedures:

- **Log Review:** Regularly review and analyze collected logs for suspicious activity, unauthorized access, or policy violations. Document review frequency and responsible personnel.
- **Incident Response:** Define and follow a documented incident response process. Investigate alerts or anomalies found in logs, escalate as needed, and record all actions taken.
- **Evidence Handling:** Ensure logs are securely stored, access-controlled, and protected from tampering. When logs are used as evidence, follow chain-of-custody procedures, document access, and preserve original files.

These procedures help ensure compliance with ISO 27001 requirements for logging, monitoring, and incident management.

