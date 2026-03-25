from transformers import T5Tokenizer, T5ForConditionalGeneration
import torch

try:
    print("Attempting to load T5 model...")
    model_name = "google/mt5-small"
    tokenizer = T5Tokenizer.from_pretrained(model_name)
    model = T5ForConditionalGeneration.from_pretrained(model_name)
    print("Successfully loaded T5 model!")
except Exception as e:
    print(f"FAILED to load T5 model: {e}")
    import traceback
    traceback.print_exc()
