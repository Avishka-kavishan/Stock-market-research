import os
import pandas as pd  # type: ignore
import json
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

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

def detect_header_and_load(path):
    """Detects the row containing 'COMPANY ID' or standard headers and loads the file."""
    try:
        if path.endswith('.csv'):
            for i in range(10):
                try:
                    df = pd.read_csv(path, skiprows=i, nrows=5)
                    df.columns = [str(c).strip().upper() for c in df.columns]
                    if 'COMPANY ID' in df.columns or 'DATE' in df.columns:
                        return pd.read_csv(path, skiprows=i)
                except:
                    continue
            return pd.read_csv(path)
        else:
            for i in range(10):
                try:
                    df = pd.read_excel(path, skiprows=i, nrows=5)
                    df.columns = [str(c).strip().upper() for c in df.columns]
                    if 'COMPANY ID' in df.columns or 'DATE' in df.columns:
                        return pd.read_excel(path, skiprows=i)
                except:
                    continue
            return pd.read_excel(path)
    except Exception as e:
        logger.error(f"Error loading {path}: {e}")
    return None

def process_file(path):
    df = detect_header_and_load(path)
    if df is None:
        return []

    # Standardize column names
    columns_map = {
        'TRADING DATE': 'date',
        'OPEN PRICE (Rs.)': 'open',
        'CLOSE PRICE (Rs.)': 'close',
        'SHARE VOLUME (No.)': 'volume',
        'TURNOVER (Rs.)': 'turnover'
    }
    
    # Rename if exactly matches, otherwise find similar
    for col in df.columns:
        scol = str(col).strip()
        if scol in columns_map:
            df.rename(columns={col: columns_map[scol]}, inplace=True)

    # Required columns check
    required = ['date', 'open', 'close', 'volume', 'turnover']
    for req in required:
        if req not in df.columns:
            logger.warning(f"Missing required column '{req}' in {path}. Columns found: {df.columns.tolist()}")
            return []

    # Clean numeric data
    for col in ['open', 'close', 'volume', 'turnover']:
        df[col] = df[col].apply(clean_numeric)
    
    # Parse dates
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df.dropna(subset=['date'], inplace=True)

    # Group by date
    daily_groups = df.groupby('date')
    
    summaries = []
    for date, group in daily_groups:
        date_str = date.strftime('%Y-%m-%d')
        total_turnover = group['turnover'].sum()
        total_volume = group['volume'].sum()
        
        # Simple gainers/losers logic
        gainers = len(group[group['close'] > group['open']])
        losers = len(group[group['close'] < group['open']])
        stable = len(group[group['close'] == group['open']])
        
        input_text = (
            f"Market summary for {date_str}. Total turnover: Rs. {format_currency(total_turnover)}. "
            f"Total share volume: {total_volume:,.1f}. "
            f"Number of companies that gained: {gainers}, declined: {losers}, remained stable: {stable}."
        )
        
        target_text = (
            f"{date_str} දින කොළඹ කොටස් වෙළඳපල මුළු පිරිවැටුම රුපියල් {format_currency_sinhala(total_turnover)} ක් විය. "
            f"එදින සමාගම් {gainers} ක මිල ඉහල ගිය අතර, සමාගම් {losers} ක මිල පහල ගියේය. "
            f"සමාගම් {stable} ක මිල නොවෙනස්ව පැවතුනි. මුළු කොටස් පරිමාව {total_volume:,.1f} ක් ලෙස සටහන් විය."
        )
        
        summaries.append({
            "text": input_text,
            "summary": target_text,
            "date": date_str
        })
    
    return summaries

def main():
    base_dir = r"c:\assignment\Stock market research\dataset\temp_extract\40Daily Shares Price List -2021-2025"
    files = ['2021 Data.xls', '2022 Data.xls', '2024 Data.xls', '2025 Data.xlsx']
    output_file = r"c:\assignment\Stock market research\data\summary_dataset.jsonl"
    
    # Load existing dates to avoid duplicates
    existing_dates = set()
    if os.path.exists(output_file):
        with open(output_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    # Extract date from "Market summary for YYYY-MM-DD."
                    words = entry['text'].split()
                    if len(words) > 3:
                        date_part = words[3].replace('.', '')
                        existing_dates.add(date_part)
                except:
                    continue
    
    logger.info(f"Loaded {len(existing_dates)} existing dates.")
    
    all_new_summaries = []
    for f in files:
        path = os.path.join(base_dir, f)
        logger.info(f"Processing {f}...")
        summaries = process_file(path)
        
        for s in summaries:
            if s['date'] not in existing_dates:
                all_new_summaries.append({
                    "text": s['text'],
                    "summary": s['summary']
                })
                existing_dates.add(s['date'])
    
    if all_new_summaries:
        logger.info(f"Adding {len(all_new_summaries)} new summary pairs to {output_file}")
        with open(output_file, 'a', encoding='utf-8') as f:
            for entry in all_new_summaries:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    else:
        logger.info("No new summaries found to add.")

if __name__ == "__main__":
    main()
