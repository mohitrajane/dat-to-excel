import pandas as pd
from pathlib import Path
from datetime import datetime
import csv
import io
import re

def parse_trial_timings(filepath: Path):
    """
    Parses trial.txt to extract (start, end) time pairs for each participant.
    Format:
    PARTICIPANT_ID
    START <ms>
    ...
    END <ms>
    """
    timings = {}
    current_participant = None
    last_start = None

    if not filepath.exists():
        print(f"Error: {filepath} not found.")
        return {}

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            # Identify Participant ID (e.g., GC4, GC1)
            # Assuming Participant IDs are alphanumeric and don't start with START/END/EFIX
            if not line.startswith(('START', 'END', 'EFIX', '.')):
                current_participant = line
                if current_participant not in timings:
                    timings[current_participant] = []
                continue

            # Identify START time
            if line.startswith('START'):
                parts = line.split()
                if len(parts) >= 2:
                    last_start = int(parts[1])

            # Identify END time and pair with START
            elif line.startswith('END'):
                parts = line.split()
                if len(parts) >= 2 and last_start is not None:
                    end_time = int(parts[1])
                    if current_participant:
                        timings[current_participant].append((last_start, end_time))
                    last_start = None

    return timings

def parse_participant_metadata(filepath: Path):
    """
    Parses a .dat file to extract sentence number, text, left, and right values.
    Format: No \t "Sentence" \t "Mask" \t Left \t Right ...
    """
    metadata = []
    if not filepath.exists():
        print(f"Warning: Metadata file {filepath} not found.")
        return []

    with open(filepath, 'r', encoding='utf-8-sig') as f:
        # Using csv reader with tab delimiter to handle quoted strings correctly
        reader = csv.reader(f, delimiter='\t', quotechar='"')
        for row in reader:
            if not row or len(row) < 5:
                continue
            
            try:
                metadata.append({
                    'sentence_no': int(row[0].strip()),
                    'sentence': row[1].strip(),
                    'left': int(row[3].strip()),
                    'right': int(row[4].strip())
                })
            except (ValueError, IndexError) as e:
                print(f"  Warning skipping line in {filepath.name}: {e}")
                continue

    return metadata

def process_experiment_results(timings_map, source_dir: Path):
    """
    Combines timings from the log with metadata from .dat files.
    """
    all_records = []

    for participant_id, trial_list in timings_map.items():
        dat_file = source_dir / f"{participant_id}.dat"
        print(f"Processing Participant: {participant_id} ({len(trial_list)} trials)")
        
        participant_metadata = parse_participant_metadata(dat_file)
        
        if not participant_metadata:
            print(f"  Skipping {participant_id}: No metadata found.")
            continue

        # Align timings and metadata by index (order)
        # We take the minimum length to avoid index out of bounds
        match_count = min(len(trial_list), len(participant_metadata))
        
        if len(trial_list) != len(participant_metadata):
            print(f"  Warning: Count mismatch for {participant_id}. "
                  f"Log has {len(trial_list)} trials, but .dat has {len(participant_metadata)} rows. "
                  f"Aligning first {match_count} records.")

        for i in range(match_count):
            start, end = trial_list[i]
            meta = participant_metadata[i]
            
            all_records.append({
                'participant Id': participant_id,
                'sentence no': meta['sentence_no'],
                'sentence': meta['sentence'],
                'start_time_ms': start,
                'end_time_ms': end,
                'duration_ms': end - start,
                'duration_sec': (end - start) / 1000.0,
                'left': meta['left'],
                'right': meta['right']
            })

    return all_records

def main():
    # Define paths
    source_dir = Path("sources")
    trial_log = source_dir / "trial.txt"
    
    # 1. Parse trial.txt for timings
    print("Parsing trial log...")
    timings_map = parse_trial_timings(trial_log)
    
    if not timings_map:
        print("No trial data found.")
        return

    # 2. Process and Merge with .dat files
    print("Merging with participant metadata...")
    final_data = process_experiment_results(timings_map, source_dir)
    
    if not final_data:
        print("No combined data to export.")
        return

    # 3. Export
    df = pd.DataFrame(final_data)
    
    # Generate filename with current date and time
    now = datetime.now().astimezone()
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    output_file = Path(f"output_{timestamp}.xlsx")

    print(f"Exporting to {output_file}...")
    try:
        df.to_excel(output_file, index=False)
        print(f"Success! Saved {len(final_data)} records.")
    except Exception as e:
        print(f"Error saving Excel file: {e}")

if __name__ == "__main__":
    main()
