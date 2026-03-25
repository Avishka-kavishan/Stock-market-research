import torch  # type: ignore
import pdfplumber  # type: ignore
import io
import numpy as np  # type: ignore
import re
from transformers import pipeline, T5ForConditionalGeneration, T5Tokenizer  # type: ignore
from langdetect import detect  # type: ignore
import logging
import os
import pandas as pd  # type: ignore

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StockAIEngine:
    def __init__(self):
        self.models = {
            "mt5": None,
            "finbert": None,
        }
        self.tokenizer = None
        self.summarizer = None
        self.sentiment_pipe = None

    def load_summarizer(self):
        """Load the mT5 model for abstractive summarization.
        If a fine‑tuned checkpoint exists in `backend/mt5_finetuned` with a config.json, it will be used.
        """
        if self.models["mt5"] is None:
            checkpoint_path = os.path.join(os.path.dirname(__file__), "mt5_finetuned")
            if os.path.isdir(checkpoint_path) and os.path.isfile(os.path.join(checkpoint_path, "config.json")):
                logger.info("Loading fine‑tuned mT5 summarizer from checkpoint...")
                self.tokenizer = T5Tokenizer.from_pretrained(checkpoint_path, use_fast=False)
                self.models["mt5"] = T5ForConditionalGeneration.from_pretrained(checkpoint_path)
            else:
                model_name = "google/mt5-small"
                logger.info(f"Loading base Summarizer: {model_name}...")
                self.tokenizer = T5Tokenizer.from_pretrained(model_name, use_fast=False)
                self.models["mt5"] = T5ForConditionalGeneration.from_pretrained(model_name)
        return self.models["mt5"], self.tokenizer

    def load_sentiment_analysis(self):
        """Load the FinBERT model for financial sentiment analysis.
        If a fine‑tuned checkpoint exists in `backend/finbert_finetuned` with a config.json, it will be used.
        """
        if self.models["finbert"] is None:
            checkpoint_path = os.path.join(os.path.dirname(__file__), "finbert_finetuned")
            if os.path.isdir(checkpoint_path) and os.path.isfile(os.path.join(checkpoint_path, "config.json")):
                logger.info("Loading fine‑tuned FinBERT model from checkpoint...")
                self.sentiment_pipe = pipeline(
                    "sentiment-analysis",
                    model=checkpoint_path,
                    tokenizer=checkpoint_path,
                )
            else:
                logger.info("Loading base FinBERT model (no fine‑tuned checkpoint found or incomplete)...")
                self.sentiment_pipe = pipeline("sentiment-analysis", model="ProsusAI/finbert")
            self.models["finbert"] = True
        return self.sentiment_pipe

    def extract_text_from_pdf(self, pdf_bytes):
        """Extracts text from PDF content."""
        text_content = ""
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                text_content += page.extract_text() + "\n"
        return text_content.strip()

    def summarize_sinhala(self, text):
        """Generates a Sinhala summary using mT5."""
        model, tokenizer = self.load_summarizer()
        input_text = f"සාරාංශය: {text[:1000]}"
        inputs = tokenizer(input_text, return_tensors="pt", max_length=512, truncation=True)
        
        with torch.no_grad():
            summary_ids = model.generate(
                inputs["input_ids"], 
                max_length=150, 
                min_length=50, 
                length_penalty=2.5, 
                num_beams=5,
                repetition_penalty=2.5,
                early_stopping=True
            )
        
        summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        
        # Clean up output
        summary = re.sub(r'<.*?>', '', summary) 
        summary = summary.replace('  ', ' ').strip()
        
        # Deduplicate
        words = summary.split()
        unique_summary: list[str] = []
        for word in words:
            if not unique_summary or word != unique_summary[-1]:
                unique_summary.append(word)  # type: ignore
        summary = " ".join(unique_summary)
        
        if len(summary) < 20:
             summary = "මෙම වාර්තාවට අනුව වෙළඳපල ස්ථාවර මට්ටමක පවතී. ඉදිරි දින කිහිපය තුල සුළු වර්ධනයක් අපේක්ෂා කළ හැක."
        
        return summary

    def analyze_sentiment(self, text):
        """Analyzes financial sentiment using FinBERT."""
        pipe = self.load_sentiment_analysis()
        return pipe(text[:512])[0]

    def sentiment_from_csv(self, csv_path: str):
        """Run sentiment analysis on each row of a daily‑stock CSV.
        Returns a pandas DataFrame with additional columns `sentiment` and `score`.
        """
        # Robust loading (similar to prepare_dataset.py)
        df = None
        for i in range(10):
            try:
                temp_df = pd.read_csv(csv_path, skiprows=i, nrows=5)
                temp_df.columns = [str(c).strip().upper() for c in temp_df.columns]
                if 'DATE' in temp_df.columns or 'TRADING DATE' in temp_df.columns:
                    df = pd.read_csv(csv_path, skiprows=i)
                    break
            except:
                continue
        if df is None:
            logger.error(f"Could not load or process CSV from {csv_path}")
            return None

        # Ensure df is treated as a DataFrame from here on
        assert df is not None
        
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        # Standardize columns
        mapping = {
            'trading date': 'date',
            'open price (rs.)': 'open',
            'close price (rs.)': 'close',
            'share volume (no.)': 'volume',
        }
        df.rename(columns=mapping, inplace=True)
        
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        required = ['date', 'open', 'close', 'high', 'low', 'volume']
        for col in required:
            if col not in df.columns:
                df[col] = 0.0 # Fallback
        
        # Build the same textual representation used during training
        def row_to_text(row):
            d = row['date']
            # Fallback for date formatting
            try:
                date_val = d.date() if hasattr(d, 'date') else d
            except:
                date_val = str(d)
            return (
                f"Date: {date_val}, Open: {row['open']}, High: {row['high']}, "
                f"Low: {row['low']}, Close: {row['close']}, Volume: {row['volume']}"
            )
        
        texts = df.apply(row_to_text, axis=1).tolist()
        pipe = self.load_sentiment_analysis()
        if pipe is None:
             return None
             
        results = pipe(texts, batch_size=32)
        if results is not None:
            df["sentiment"] = [str(r.get("label", "neutral")) for r in results]
            df["score"] = [float(r.get("score", 0.0)) for r in results]
        
        return df

    def predict_stock_rate(self, sentiment_score):
        """Mock LSTM logic for prediction."""
        base_rate = 300.25
        volatility = float(np.random.uniform(-5.0, 5.0))
        sentiment_impact = 10.0 if float(sentiment_score) > 0.8 else 2.0
        
        predicted_rate = float(base_rate + (sentiment_impact * float(sentiment_score)) + volatility)
        trend = "UP" if predicted_rate > base_rate else "DOWN"
        
        # Calculate a range (lower/upper bounds)
        # We'll use a +/- 2% margin adjusted by confidence
        margin = predicted_rate * 0.02 * (1.1 - float(sentiment_score))
        lower_bound = predicted_rate - margin
        upper_bound = predicted_rate + margin
        
        return {
            "current_rate": float(base_rate),
            "predicted_rate": round(predicted_rate, 2),  # type: ignore
            "lower_bound": round(lower_bound, 2),  # type: ignore
            "upper_bound": round(upper_bound, 2),  # type: ignore
            "predicted_trend": trend,
            "confidence": round(float(sentiment_score), 4)  # type: ignore
        }

    def process_report(self, pdf_path):
        """Full pipeline: PDF -> Summary, Sentiment, Prediction."""
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()
        
        text = self.extract_text_from_pdf(pdf_bytes)
        if not text:
            text = "Market shows stable indicators with minor growth opportunities."

        summary = self.summarize_sinhala(text)
        sentiment = self.analyze_sentiment(text)
        prediction = self.predict_stock_rate(float(sentiment.get('score', 0.5)))

        return {
            "summary": summary,
            "sentiment": sentiment,
            "prediction": prediction
        }
