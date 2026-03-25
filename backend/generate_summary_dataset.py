# generate_summary_dataset.py
"""Generate a Sinhala abstractive summary dataset using rule‑based templates (Option C).

This script aggregates daily stock data to produce summary pairs:
- Text: Extensive market metrics for the day.
- Target: A descriptive summary in Sinhala.
"""

import argparse
import os
import pandas as pd  # type: ignore
import json

def clean_numeric(val):
    if isinstance(val, str):
        return float(val.replace(',', '').replace('"', '').strip())
    try:
        return float(val)
    except:
        return 0.0

def format_currency(val):
    if val >= 1_000_000_000:
        return f"{val/1_000_000_000:.2f} billion"
    if val >= 1_000_000:
        return f"{val/1_000_000:.2f} million"
    return f"{val:.2f}"

def format_currency_sinhala(val):
    if val >= 1_000_000_000:
        return f"බිලියන {val/1_000_000_000:.2f}"
    if val >= 1_000_000:
        return f"මිලියන {val/1_000_000:.2f}"
    return f"{val:.2f}"

def main(csv_path: str, output_file: str = "data/summary_dataset.jsonl"):
    print(f"Loading data from {csv_path}...")
    
    # Robust header detection
    df = None
    try:
        for i in range(10):
            try:
                temp_df = pd.read_csv(csv_path, skiprows=i, nrows=5)
                temp_df.columns = [str(c).strip().upper() for c in temp_df.columns]
                if 'TRADING DATE' in temp_df.columns or 'DATE' in temp_df.columns:
                    df = pd.read_csv(csv_path, skiprows=i)
                    break
            except:
                continue
        if df is None:
            df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return

    if df is None:
        print(f"Could not find valid headers in {csv_path}")
        return

    df.columns = [str(c).strip().upper() for c in df.columns]

    columns_map = {
        'TRADING DATE': 'date',
        'DATE': 'date',
        'OPEN PRICE (RS.)': 'open',
        'OPEN': 'open',
        'CLOSE PRICE (RS.)': 'close',
        'CLOSE': 'close',
        'SHARE VOLUME (NO.)': 'volume',
        'VOLUME': 'volume',
        'TURNOVER (RS.)': 'turnover',
        'TURNOVER': 'turnover'
    }
    
    # Direct mapping
    new_cols = {}
    for col in df.columns:  # type: ignore
        col_str = str(col)
        if col_str in columns_map:
            new_cols[col_str] = columns_map[col_str]
    
    df.rename(columns=new_cols, inplace=True)  # type: ignore
    
    # Fallback to identify columns if mapping failed
    required = ['date', 'open', 'close', 'volume']
    for req in required:
        if req not in df.columns:  # type: ignore
            # Try fuzzy match
            for col in df.columns:  # type: ignore
                if req.upper() in col:
                    df.rename(columns={col: req}, inplace=True)
                    break

    # Process numeric columns
    for col in ['open', 'close', 'volume', 'turnover']:
        if col in df.columns:
            df[col] = df[col].apply(clean_numeric)
        else:
            df[col] = 0.0 # Default if missing
    
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df.dropna(subset=['date'], inplace=True)

    # Group by date
    daily_groups = df.groupby('TRADING DATE')
    
    dataset = []
    
    for date, group in daily_groups:
        date_str = date.strftime('%Y-%m-%d')
        total_turnover = group['TURNOVER (Rs.)'].sum()
        total_volume = group['SHARE VOLUME (No.)'].sum()
        
        gainers = len(group[group['CLOSE PRICE (Rs.)'] > group['OPEN PRICE (Rs.)']])
        losers = len(group[group['CLOSE PRICE (Rs.)'] < group['OPEN PRICE (Rs.)']])
        stable = len(group[group['CLOSE PRICE (Rs.)'] == group['OPEN PRICE (Rs.)']])
        
        # English description (Input for model)
        input_text = (
            f"Market summary for {date_str}. Total turnover: Rs. {format_currency(total_turnover)}. "
            f"Total share volume: {total_volume:,}. "
            f"Number of companies that gained: {gainers}, declined: {losers}, remained stable: {stable}."
        )
        
        # Sinhala summary (Target for model)
        target_text = (
            f"{date_str} දින කොළඹ කොටස් වෙළඳපල මුළු පිරිවැටුම රුපියල් {format_currency_sinhala(total_turnover)} ක් විය. "
            f"එදින සමාගම් {gainers} ක මිල ඉහල ගිය අතර, සමාගම් {losers} ක මිල පහල ගියේය. "
            f"සමාගම් {stable} ක මිල නොවෙනස්ව පැවතුනි. මුළු කොටස් පරිමාව {total_volume:,} ක් ලෙස සටහන් විය."
        )
        
        dataset.append({
            "text": input_text,
            "summary": target_text
        })

    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in dataset:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
            
    print(f"Generated {len(dataset)} summary pairs at {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate Sinhala summary dataset from stock CSV")
    parser.add_argument("csv_path", help="Path to the daily stock CSV file")
    parser.add_argument("--output", default="data/summary_dataset.jsonl", help="Output JSONL file")
    args = parser.parse_args()
    main(args.csv_path, args.output)
