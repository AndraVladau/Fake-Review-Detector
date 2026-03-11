import sys
import json
import joblib
import pandas as pd
from textblob import TextBlob
from scipy.sparse import hstack, csr_matrix
import pandas as pd
import string
from nltk.corpus import stopwords

def preprocess_text(text):
    if pd.isna(text):
        return ""
    
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    stop_words = set(stopwords.words('english'))
    tokens = text.split()
    filtered_tokens = [word for word in tokens if word not in stop_words]
    
    return ' '.join(filtered_tokens)

def handcraft_features(data):
    features = {}
    if not data:
        features['char_count'] = 0
        features['word_count'] = 0
        features['polarity'] = 0
        features['subjectivity'] = 0
        return features

    textBlob = TextBlob(data)
    features['char_count'] = len(data)
    features['word_count'] = len(data.split())
    features['polarity'] = textBlob.sentiment.polarity
    features['subjectivity'] = textBlob.sentiment.subjectivity
    return features

try:
    
    input_text = sys.stdin.read()
    if not input_text:
        raise ValueError("No input received via stdin.")

    input_data = json.loads(input_text)
    
    texts = [item["text"] for item in input_data]
    df = pd.DataFrame({"Review Text": texts})
    df["Review Text"] = df["Review Text"].apply(preprocess_text)

    model = joblib.load("model/fake_review_model.joblib")
    vectorizer = joblib.load("model/tf_idf_vectorizer.joblib")
    scaler = joblib.load("model/scaler.joblib")

    tfidf_features = vectorizer.transform(df["Review Text"])

    handcrafted = df["Review Text"].apply(handcraft_features).apply(pd.Series)
    handcrafted_scaled = scaler.transform(handcrafted)

    final_features = hstack([tfidf_features, csr_matrix(handcrafted_scaled)])

    predicted_labels = model.predict(final_features)
    probabilities = model.predict_proba(final_features)

    results = []
    for i, item in enumerate(input_data):
        predicted_label_index = predicted_labels[i]
        confidence_score = probabilities[i, predicted_label_index] * 100

        label = "Computer" if predicted_labels[i] == 1 else "Human"

        results.append({
            **item,
            "predictedLabel": label,
            "confidence": round(confidence_score)
        })
    print(json.dumps(results), flush=True)

except Exception as e:
    print("ERROR:", str(e), file=sys.stderr)
    sys.exit(1)
