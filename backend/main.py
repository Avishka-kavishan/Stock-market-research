from fastapi import FastAPI, UploadFile, File, HTTPException  # type: ignore
from fastapi.middleware.cors import CORSMiddleware  # type: ignore
from ai_engine import StockAIEngine  # type: ignore
import logging
from langdetect import detect  # type: ignore

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Stock Market Research AI")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the AI Engine
ai_engine = StockAIEngine()

@app.get("/")
async def health_check():
    return {"status": "online", "message": "Backend AI services are active."}

@app.post("/analyze")
async def analyze_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    try:
        # Read file content
        contents = await file.read()
        
        # Extract text first to detect language
        text_content = ai_engine.extract_text_from_pdf(contents)
        
        if not text_content or len(text_content.strip()) < 10:
             # Fallback if PDF is empty or mostly images
             text_content = "Market report data extraction limited. Analyzing available indicators."

        # Process using the core engine
        summary = ai_engine.summarize_sinhala(text_content)
        sentiment = ai_engine.analyze_sentiment(text_content)
        prediction = ai_engine.predict_stock_rate(sentiment.get('score', 0.5))

        return {
            "filename": file.filename,
            "language_detected": detect(text_content[:100]) if text_content else "unknown",
            "abstractive_summary": summary,
            "sentiment": sentiment,
            "prediction": prediction
        }

    except Exception as e:
        logger.error(f"Error processing PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI Engine Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn  # type: ignore
    uvicorn.run(app, host="0.0.0.0", port=8000)
