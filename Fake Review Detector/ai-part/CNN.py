import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.preprocessing import StandardScaler
from textblob import TextBlob
from scipy.sparse import csr_matrix, hstack
from sklearn.utils.class_weight import compute_class_weight
import os
import joblib
from AUC_PR_Curves import plot_auc_pr_curves
from dataPreprocessing import preprocess_text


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


def feature_extraction(train_data, val_data, test_data):
    tf_idf_vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 3))
    tf_idf_features_train = tf_idf_vectorizer.fit_transform(train_data['Review Text'])
    tf_idf_features_val = tf_idf_vectorizer.transform(val_data['Review Text'])
    tf_idf_features_test = tf_idf_vectorizer.transform(test_data['Review Text'])

    handcrafted_features_train = train_data['Review Text'].apply(handcraft_features).apply(pd.Series)
    handcrafted_features_val = val_data['Review Text'].apply(handcraft_features).apply(pd.Series)
    handcrafted_features_test = test_data['Review Text'].apply(handcraft_features).apply(pd.Series)

    scaler = StandardScaler()
    handcrafted_features_train = scaler.fit_transform(handcrafted_features_train)
    handcrafted_features_val = scaler.transform(handcrafted_features_val)
    handcrafted_features_test = scaler.transform(handcrafted_features_test)

    return (tf_idf_features_train, handcrafted_features_train,
            tf_idf_features_val, handcrafted_features_val,
            tf_idf_features_test, handcrafted_features_test,
            tf_idf_vectorizer, scaler)


def train_model(X_train, y_train, class_weights):
    model = Sequential([
        Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
        Dropout(0.5),
        Dense(64, activation='relu'),
        Dropout(0.3),
        Dense(1, activation='sigmoid')
    ])

    model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    model.fit(X_train, y_train, epochs=16, batch_size=16, validation_split=0.1, class_weight=class_weights)

    return model


def evaluation(model, X_test, y_test):
    y_pred = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, y_pred))
    print("Precision:", precision_score(y_test, y_pred))
    print("Recall:", recall_score(y_test, y_pred))
    print("F1 Score:", f1_score(y_test, y_pred))
    print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
    print(classification_report(y_test, y_pred, target_names=["Human", "Computer"]))

    plot_auc_pr_curves(y_test, y_pred, "CNN")


def save_model(model, tf_idf_vectorizer, scaler):
    joblib.dump(model,"C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/fake_review_model.joblib")
    joblib.dump(tf_idf_vectorizer, "C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/tf_idf_vectorizer.joblib")
    joblib.dump(scaler, "C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/model/scaler.joblib")


def cnn_main():
    filename = "C:/Users/aivla/Desktop/Andra/College/Licenta/Fake-Review-Detector/data/reviews_data.csv"
    data = pd.read_csv(filename)[["Review Text", "Label"]].dropna()

    data['Review Text'] = data['Review Text'].astype(str)
    data['Review Text'] = data['Review Text'].apply(preprocess_text)

    y = data['Label'].apply(lambda x: 1 if x == 'Computer' else 0)

    X_train, X_temp, y_train, y_temp = train_test_split(
        data, y, test_size=0.3, random_state=42
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.5, random_state=42
    )

    (tf_idf_features_train, handcrafted_features_train,
     tf_idf_features_val, handcrafted_features_val,
     tf_idf_features_test, handcrafted_features_test,
     tf_idf_vectorizer, scaler) = feature_extraction(X_train, X_val, X_test)

    X_train = hstack([tf_idf_features_train, csr_matrix(handcrafted_features_train)])
    X_val = hstack([tf_idf_features_val, csr_matrix(handcrafted_features_val)])
    X_test = hstack([tf_idf_features_test, csr_matrix(handcrafted_features_test)])

    model = train_model(X_train, y_train)

    print("\n=== Validation Evaluation ===")
    evaluation(model, X_val, y_val)

    print("\n=== Test Evaluation ===")
    evaluation(model, X_test, y_test)

    save_model(model, tf_idf_vectorizer, scaler)


cnn_main()

