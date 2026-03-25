# prepare_dataset.py
"""Prepare a sentiment dataset for fine‑tuning FinBERT.

Supports CSV, XLS, and XLSX formats. Automatically detects headers and cleans data.
"""

import argparse
import os
import pandas as pd  # type: ignore
import numpy as np  # type: ignore
import logging
from sklearn.preprocessing import LabelEncoder  # type: ignore
from datasets import Dataset  # type: ignore
from transformers import AutoTokenizer  # type: ignore

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def label_return(ret: float) -> str:
    """Simple rule‑based sentiment label."""
    if pd.isna(ret):
        return "neutral"
    if ret > 0.01:
        return "positive"
    if ret < -0.01:
        return "negative"
    return "neutral"

def clean_numeric(val):
    if isinstance(val, str):
        return float(val.replace(',', '').replace('"', '').strip())
    try:
        return float(val)
    except:
        return 0.0

def row_to_text(row) -> str:
    try:
        date_str = row['date'].strftime('%Y-%m-%d') if hasattr(row['date'], 'strftime') else str(row['date'])
        return (
            f"Date: {date_str}, Open: {row['open']}, High: {row['high']}, "
            f"Low: {row['low']}, Close: {row['close']}, Volume: {row['volume']}"
        )
    except Exception as e:
        return ""

def detect_header_and_load(path):
    """Detects the row containing 'COMPANY ID' or standard headers and loads the file."""
    try:
        if path.endswith('.csv'):
            # Try to find 'COMPANY ID' in the first 10 rows
            for i in range(10):
                try:
                    df = pd.read_csv(path, skiprows=i, nrows=5)
                    df.columns = [str(c).strip().upper() for c in df.columns]
                    if 'COMPANY ID' in df.columns or 'DATE' in df.columns:
                        return pd.read_csv(path, skiprows=i)
                except:
                    continue
            # If nothing found, try loading with default headers
            return pd.read_csv(path)
        else:
            # Excel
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

def main(path: str, output_dir: str = "data"):
    if not os.path.exists(path):
        logger.error(f"File not found: {path}")
        return
        
    os.makedirs(output_dir, exist_ok=True)
    
    logger.info(f"Loading and processing {path}...")
    df = detect_header_and_load(path)
    if df is None:
        logger.error(f"Could not load data from {path}. Ensure it has a 'COMPANY ID' column.")
        return

    # Flexible column mapping
    target_columns = {
        'TRADING DATE': 'date',
        'OPEN PRICE (Rs.)': 'open',
        'PRICE HIGH (Rs.)': 'high',
        'PRICE LOW (Rs.)': 'low',
        'CLOSE PRICE (Rs.)': 'close',
        'SHARE VOLUME (No.)': 'volume'
    }
    
    processed_cols = {}
    for col in df.columns:
        normalized = " ".join(str(col).split())
        for target_key, mapped_name in target_columns.items():
            if normalized == target_key:
                processed_cols[col] = mapped_name
    
    if len(processed_cols) < len(target_columns):
        missing = set(target_columns.values()) - set(processed_cols.values())
        logger.warning(f"Missing some expected columns: {missing}. Attempting to proceed with available columns.")

    df.rename(columns=processed_cols, inplace=True)
    
    # Required columns for sentiment calculation
    required = ['date', 'open', 'close', 'high', 'low', 'volume']
    for req in required:
        if req not in df.columns:
            logger.error(f"Required column '{req}' not found after mapping. Available: {df.columns.tolist()}")
            return

    # Parse dates
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Clean numeric columns
    for col in ['open', 'high', 'low', 'close', 'volume']:
        df[col] = df[col].apply(clean_numeric)
    
    # Drop rows with critical issues
    df.dropna(subset=['date'], inplace=True)
    
    # Compute daily return (with safety)
    df["return"] = np.where(df["open"] != 0, (df["close"] - df["open"]) / df["open"], 0)
    df["sentiment"] = df["return"].apply(label_return)
    df["text"] = df.apply(row_to_text, axis=1)
    
    # Remove empty text rows
    df = df[df["text"] != ""]

    if df.empty:
        logger.error("No valid data rows after processing.")
        return

    # Encode labels
    le = LabelEncoder()
    df["label"] = le.fit_transform(df["sentiment"])
    logger.info(f"Labels mapping: {dict(zip(le.classes_, le.transform(le.classes_)))}")

    # Train/validation split
    train_df = df.sample(frac=0.8, random_state=42)
    val_df = df.drop(train_df.index)

    if len(train_df) == 0:
        logger.error("Training set is empty.")
        return

    # Tokenizer
    logger.info("Initializing tokenizer...")
    try:
        tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
    except Exception as e:
        logger.error(f"Could not load tokenizer: {e}. Check internet connection.")
        return

    def tokenize(batch):
        return tokenizer(batch["text"], padding="max_length", truncation=True, max_length=128)

    train_dataset = Dataset.from_pandas(train_df[["text", "label"]])
    val_dataset = Dataset.from_pandas(val_df[["text", "label"]] if not val_df.empty else train_df[["text", "label"]].head(0))

    train_dataset = train_dataset.map(tokenize, batched=True)
    if not val_df.empty:
        val_dataset = val_dataset.map(tokenize, batched=True)

    # Keep only needed columns
    train_dataset = train_dataset.remove_columns(["text"])
    if not val_df.empty:
        val_dataset = val_dataset.remove_columns(["text"])

    train_dataset.set_format(type="torch", columns=["input_ids", "attention_mask", "label"])
    if not val_df.empty:
        val_dataset.set_format(type="torch", columns=["input_ids", "attention_mask", "label"])

    logger.info(f"Saving datasets to {output_dir}...")
    train_dataset.save_to_disk(os.path.join(output_dir, "train"))
    if not val_df.empty:
        val_dataset.save_to_disk(os.path.join(output_dir, "val"))
    
    logger.info(f"Successfully processed {len(df)} rows. Saved {len(train_df)} training and {len(val_df)} validation rows.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare FinBERT sentiment dataset from stock CSV or Excel")
    parser.add_argument("path", help="Path to the stock data file (CSV, XLS, or XLSX)")
    parser.add_argument("--output_dir", default="data", help="Directory to store Arrow files")
    args = parser.parse_args()
    main(args.path, args.output_dir)
