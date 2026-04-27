import pandas as pd
from pathlib import Path
from datetime import datetime
import os

def read_dat_files(source_dir: Path) -> pd.DataFrame:
    """
    Reads all .dat files from the specified directory and combines them into a single DataFrame.
    """
    if not source_dir.exists():
        print(f"Error: '{source_dir}' directory not found.")
        return pd.DataFrame()

    # Find all .dat files
    dat_files = list(source_dir.glob("*.dat"))
    
    if not dat_files:
        print("No .dat files found in the 'sources' directory.")
        return pd.DataFrame()

    print(f"Found {len(dat_files)} .dat files. Processing...")
    
    all_dfs = []
    for dat_file in dat_files:
        print(f"Reading: {dat_file.name}")
        try:
            # Using sep=None and engine='python' to auto-detect separators
            df = pd.read_csv(dat_file, sep=None, engine='python')
            all_dfs.append(df)
        except Exception as e:
            print(f"  Warning: Could not read {dat_file.name}: {e}")

    if not all_dfs:
        print("No valid data found in the files.")
        return pd.DataFrame()

    # Combine all dataframes
    print("Combining data...")
    return pd.concat(all_dfs, ignore_index=True)

def save_to_excel(df: pd.DataFrame, output_dir: Path):
    """
    Saves the provided DataFrame as an Excel file with a timestamped filename.
    Automatically detects and uses the system's local timezone.
    """
    if df.empty:
        print("No data available to save.")
        return

    # Automatically detect system local timezone
    now = datetime.now().astimezone()

    # Generate filename with current date and time
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    output_file = output_dir / f"output_{timestamp}.xlsx"

    # Save to Excel
    print(f"Saving to {output_file}...")
    try:
        df.to_excel(output_file, index=False)
        # Displaying the timezone name for clarity
        tz_name = now.tzname() or "local time"
        print(f"Done! File saved successfully at {now.strftime('%I:%M %p')} {tz_name}.")
    except Exception as e:
        print(f"Error saving Excel file: {e}")

def main():
    # Define paths
    source_dir = Path("sources")
    output_dir = Path(".")
    
    # 1. Read and combine files
    combined_df = read_dat_files(source_dir)
    
    # 2. Save to Excel
    save_to_excel(combined_df, output_dir)

if __name__ == "__main__":
    main()
