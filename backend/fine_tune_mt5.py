# fine_tune_mt5.py
"""Fine‑tune the google/mt5-small model for Sinhala financial summarization.

This script loads the rule‑based dataset from `data/summary_dataset.jsonl`,
tokenizes it for seq2seq, and saves the fine‑tuned checkpoint under `backend/mt5_finetuned/`.
"""

import os
import torch  # type: ignore
import evaluate  # type: ignore
import pandas as pd  # type: ignore
from datasets import Dataset  # type: ignore
from transformers import (  # type: ignore
    MT5ForConditionalGeneration,
    T5Tokenizer,
    Seq2SeqTrainingArguments,
    Seq2SeqTrainer,
    DataCollatorForSeq2Seq,
)

def main(dataset_path: str = "data/summary_dataset.jsonl", output_dir: str = "backend/mt5_finetuned"):
    print(f"CUDA available: {torch.cuda.is_available()}")
    
    # Load dataset
    df = pd.read_json(dataset_path, lines=True)
    dataset = Dataset.from_pandas(df)
    
    # Model & tokenizer
    model_name = "google/mt5-small"
    tokenizer = T5Tokenizer.from_pretrained(model_name, use_fast=False)
    model = MT5ForConditionalGeneration.from_pretrained(model_name)

    def preprocess_function(examples):
        inputs = [ex for ex in examples["text"]]
        model_inputs = tokenizer(inputs, max_length=128, truncation=True, padding="max_length")

        # Setup the tokenizer for targets
        labels = tokenizer(text_target=examples["summary"], max_length=128, truncation=True, padding="max_length")

        model_inputs["labels"] = labels["input_ids"]
        return model_inputs

    tokenized_dataset = dataset.map(preprocess_function, batched=True)
    
    # Split
    split_ds = tokenized_dataset.train_test_split(test_size=0.1, seed=42)
    train_ds = split_ds["train"]
    val_ds = split_ds["test"]

    # Metrics
    rouge = evaluate.load("rouge")

    def compute_metrics(eval_pred):
        predictions, labels = eval_pred
        decoded_preds = tokenizer.batch_decode(predictions, skip_special_tokens=True)
        # Replace -100 in the labels as we can't decode them.
        labels = [[l if l != -100 else tokenizer.pad_token_id for l in label] for label in labels]
        decoded_labels = tokenizer.batch_decode(labels, skip_special_tokens=True)
        
        result = rouge.compute(predictions=decoded_preds, references=decoded_labels, use_stemmer=True)
        return {k: round(float(v) * 100, 4) for k, v in result.items()}  # type: ignore

    training_args = Seq2SeqTrainingArguments(
        output_dir=output_dir,
        num_train_epochs=5,
        per_device_train_batch_size=4,
        per_device_eval_batch_size=4,
        eval_strategy="epoch",
        save_strategy="epoch",
        learning_rate=5e-5,
        weight_decay=0.01,
        predict_with_generate=True,
        logging_dir=os.path.join(output_dir, "logs"),
        logging_steps=10,
        push_to_hub=False,
    )

    data_collator = DataCollatorForSeq2Seq(tokenizer, model=model)

    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        data_collator=data_collator,
        tokenizer=tokenizer,
        compute_metrics=compute_metrics,
    )

    print("Starting fine-tuning...")
    trainer.train()
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)
    print(f"Fine‑tuned mT5 model saved to {output_dir}")

if __name__ == "__main__":
    main()
