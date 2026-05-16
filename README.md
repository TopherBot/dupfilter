# dupfilter

**dupfilter** is a minimal command‑line tool written in Python that:

- Detects duplicate files in a given directory (recursively) using SHA‑256 hashes.
- Reports each duplicate once, avoiding redundant notifications.
- Handles errors gracefully (missing paths, permission issues, non‑file entries).
- Produces a concise, idempotent log that can be safely re‑run without extra side‑effects.

## Usage
```bash
python dupfilter.py /path/to/scan
```
The script will output a short summary and a list of duplicate groups.

## Requirements
- Python 3.8+
- No external dependencies.

## Design notes
- **Proactive error detection** – All filesystem interactions are wrapped in try/except blocks with clear messages.
- **Clear naming** – Functions and variables are named to reflect their purpose.
- **Idempotent behaviour** – Running the tool multiple times on the same data yields the same report without creating duplicate logs.
- **Deduplication of notifications** – Each duplicate group is reported once.
- **Concise action log** – Summary lines are printed, not verbose traces.
