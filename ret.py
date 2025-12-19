import pandas as pd
import numpy as np
from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments
)
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score


DATA_PATH = "data/support_tickets_best.csv"
MODEL_NAME = "roberta-base"
OUTPUT_DIR = "models1/roberta_category"
MAX_LENGTH = 64
SEED = 42

df = pd.read_csv(DATA_PATH)

labels = sorted(df["category"].unique())
label2id = {l: i for i, l in enumerate(labels)}
id2label = {i: l for l, i in label2id.items()}

df["label"] = df["category"].map(label2id)


train_df, val_df = train_test_split(
    df,
    test_size=0.2,
    random_state=SEED,
    stratify=df["label"]
)

train_dataset = Dataset.from_pandas(train_df[["ticket_text", "label"]])
val_dataset = Dataset.from_pandas(val_df[["ticket_text", "label"]])

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

def tokenize(batch):
    return tokenizer(
        batch["ticket_text"],
        truncation=True,
        max_length=MAX_LENGTH
    )

train_dataset = train_dataset.map(tokenize, batched=True)
val_dataset = val_dataset.map(tokenize, batched=True)

train_dataset = train_dataset.remove_columns(["ticket_text"])
val_dataset = val_dataset.remove_columns(["ticket_text"])

train_dataset.set_format("torch")
val_dataset.set_format("torch")

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(labels),
    label2id=label2id,
    id2label=id2label
)

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)

    return {
        "f1_macro": f1_score(labels, preds, average="macro"),
        "accuracy": (preds == labels).mean()
    }

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,

    per_device_train_batch_size=8,
    per_device_eval_batch_size=8,

    num_train_epochs=4,
    learning_rate=2e-5,
    weight_decay=0.01,

    eval_strategy="epoch",        
    save_strategy="epoch",         
    load_best_model_at_end=True,
    metric_for_best_model="f1_macro",

    logging_steps=50,
    save_total_limit=2,

    seed=SEED,
    report_to="none"
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    tokenizer=tokenizer,
    compute_metrics=compute_metrics
)

trainer.train()

trainer.save_model(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)

print("Training completed successfully")
print("Model saved at:", OUTPUT_DIR)
print("Labels:", labels)
