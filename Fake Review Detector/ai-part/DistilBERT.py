import pandas as pd
import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification, Trainer, TrainingArguments
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from datasets import Dataset
from AUC_PR_Curves import plot_auc_pr_curves


def tokenize_function(data):
        tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')
        return tokenizer(data['Review Text'], truncation=True, padding='max_length', max_length=128)


def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    return {
        'accuracy': accuracy_score(labels, preds),
        'precision': precision_score(labels, preds),
        'recall': recall_score(labels, preds),
        'f1': f1_score(labels, preds),
    }


def save_model(model):
    model_path = "C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/distilbert"
    model.save_pretrained(model_path)
    tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')
    tokenizer.save_pretrained(model_path)


def distilbert_main():
    filename = "C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/data/reviews_data.csv"
    data = pd.read_csv(filename)[["Review Text", "Label"]].dropna()
    data['Label'] = data['Label'].apply(lambda x: 1 if x == 'Computer' else 0)

    data = Dataset.from_pandas(data)
    data = data.map(tokenize_function, batched=True)
    data = data.rename_column("Label", "labels")
    data.set_format(type='torch', columns=['input_ids', 'attention_mask', 'labels'])

    train_test = data.train_test_split(test_size=0.2, seed=42)
    y_train = train_test['train']
    y_test = train_test['test']

    model = DistilBertForSequenceClassification.from_pretrained('distilbert-base-uncased', num_labels=2)

    training_args = TrainingArguments(
        output_dir="./results-DistilBERT",
        learning_rate=2e-5,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        num_train_epochs=3,
        weight_decay=0.01,
        logging_dir='./logs',
        logging_steps=10,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=y_train,
        eval_dataset=y_test,
        compute_metrics=compute_metrics,
    )

    trainer.train()

    predictions = trainer.predict(y_test)
    print(classification_report(y_test['labels'], predictions.predictions.argmax(-1), target_names=["Human", "Computer"]))

    preds = torch.nn.functional.softmax(torch.tensor(predictions.predictions), dim=-1)
    y_pred = preds[:, 1].numpy()
    y_test = predictions.label_ids
    plot_auc_pr_curves(y_test, y_pred, "DistilBERT")
    
    save_model(model)


distilbert_main()
