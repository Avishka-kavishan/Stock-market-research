import sys
import os
import argparse
import json
from ai_engine import StockAIEngine

def main():
    parser = argparse.ArgumentParser(description="Stock Market AI Analyzer (Direct Code Mode)")
    parser.add_argument("--file", type=str, required=True, help="Path to the PDF stock market report")
    parser.add_argument("--export", type=str, help="Export results to a JSON file")
    
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' not found.")
        sys.exit(1)

    print(f"\n🚀 Analyzing Report: {os.path.basename(args.file)}")
    print("-" * 50)

    engine = StockAIEngine()
    
    try:
        results = engine.process_report(args.file)
        
        print("\n📝 [සාරාංශය - Summary (Sinhala)]")
        print(results['summary'])
        
        print(f"\n📊 [මනෝභාවය - Market Mood]")
        print(f"Label: {results['sentiment']['label']}")
        print(f"Confidence: {(results['sentiment']['score']*100):.2f}%")
        
        print(f"\n🔮 [අනාවැකිය - Stock Forecast]")
        print(f"Current Rate: Rs. {results['prediction']['current_rate']}")
        print(f"Predicted Rate: Rs. {results['prediction']['predicted_rate']}")
        print(f"Trend: {results['prediction']['predicted_trend']}")

        if args.export:
            with open(args.export, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=4, ensure_ascii=False)
            print(f"\n✅ Results exported to: {args.export}")

    except Exception as e:
        print(f"\n❌ Error during processing: {str(e)}")

if __name__ == "__main__":
    main()
