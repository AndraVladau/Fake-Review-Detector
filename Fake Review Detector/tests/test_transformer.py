import pandas as pd
import torch
from transformers import RobertaTokenizer, RobertaForSequenceClassification
import numpy as np

tokenizer = RobertaTokenizer.from_pretrained("C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/roberta")
model = RobertaForSequenceClassification.from_pretrained("C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/roberta")
model.eval()

test_file = "C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/data/reviews_test_data.csv"
data = pd.read_csv(test_file)[["Review Text", "Label"]].dropna()

data['Label'] = data['Label'].apply(lambda x: 1 if x == 'Computer' else 0)

def predict_roberta(texts, tokenizer, model):
    results = []

    with torch.no_grad():
        for text in texts:
            inputs = tokenizer(text, return_tensors="pt", truncation=True, padding='max_length', max_length=128)
            outputs = model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
            prob_computer = probs[0][1].item()
            label = "Computer" if prob_computer > 0.5 else "Human"
            confidence = round(prob_computer * 100, 2) if label == "Computer" else round((1 - prob_computer) * 100, 2)

            results.append({
                "Review Text": text,
                "predictedLabel": label,
                "confidence": confidence
            })

    return results

results = predict_roberta(data["Review Text"].tolist(), tokenizer, model)

for result in results:
    print(f"[{result['predictedLabel']}] ({result['confidence']}%): {result['Review Text'][:80]}...")

