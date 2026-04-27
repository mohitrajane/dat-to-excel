# Data-to-Excel Converter

A utility to process experiment results from a trial log and merge them with participant-specific metadata.

## Data Expectations

The script expects the following files inside the `sources/` directory:

1.  **`trial.txt`**: 
    - This is the primary experiment log.
    - It must contain Participant IDs followed by `START` and `END` timing blocks.
    - Each block corresponds to a single sentence trial in sequential order.

2.  **Participant Metadata Files (`.dat`)**:
    - For every Participant ID listed in `trial.txt`, there must be a matching file named `<Participant_ID>.dat` (e.g., `GC4.dat`).
    - These files should be tab-separated and contains columns for Sentence Number, Sentence Text, and numeric values (Left/Right).

## Project Structure

```text
dat-to-excel/
├── sources/
│   ├── trial.txt          # Main experiment log
│   ├── GC1.dat            # Metadata for participant GC1
│   ├── GC2.dat            # Metadata for participant GC2
│   └── ...                # Other .dat files
├── main.py                # Processing logic
├── pyproject.toml         # Dependencies (pandas, openpyxl)
└── README.md
```

## How to Run

Ensure you have `uv` installed, then run:

```bash
uv run main.py
```

## Output

The script generates a CSV file named `output_YYYY-MM-DD_HH-MM-SS.csv` in the root directory. This file contains merged data including:
- Participant ID
- Sentence Details (No, Text)
- Timing (Start, End, Duration)
- Metadata (Left, Right)
