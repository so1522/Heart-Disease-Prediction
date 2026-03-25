import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

from preprocessing import handle_missing_values, scale_features, perform_feature_selection

# Directories
DATA_PATH = '../data/heart_disease_data.csv'
MODELS_DIR = '../models/'
OUTPUTS_DIR = '../outputs/'

os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)

def perform_eda(df):
    print("Generating EDA visualizations...")

    # Target Distribution
    plt.figure(figsize=(6,4))
    sns.countplot(x='target', data=df)
    plt.title("Target Distribution (Heart Disease)")
    plt.savefig(os.path.join(OUTPUTS_DIR, 'target_distribution.png'))
    plt.close()

    # Correlation Heatmap
    plt.figure(figsize=(12,10))
    sns.heatmap(df.corr(), cmap='coolwarm', annot=False)
    plt.title("Feature Correlation Heatmap")
    plt.savefig(os.path.join(OUTPUTS_DIR, 'correlation_heatmap.png'))
    plt.close()

    # Histogram of features
    df.hist(figsize=(12,10))
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUTS_DIR, 'feature_distribution.png'))
    plt.close()


def plot_model_comparison(results):
    print("Generating Model Comparison Graph...")

    models = [r[0] for r in results]
    accuracy = [r[1] for r in results]
    precision = [r[2] for r in results]
    recall = [r[3] for r in results]
    f1 = [r[4] for r in results]

    x = np.arange(len(models))

    plt.figure(figsize=(10,6))
    plt.bar(x - 0.2, accuracy, width=0.2, label='Accuracy')
    plt.bar(x, precision, width=0.2, label='Precision')
    plt.bar(x + 0.2, recall, width=0.2, label='Recall')

    plt.xticks(x, models, rotation=20)
    plt.ylabel("Score")
    plt.title("Model Comparison")
    plt.legend()
    plt.tight_layout()

    plt.savefig(os.path.join(OUTPUTS_DIR, 'model_comparison.png'))
    plt.close()


def train_and_evaluate():
    print('Loading dataset...')
    df = pd.read_csv(DATA_PATH)
    
    print('Handling missing values...')
    df = handle_missing_values(df)

    # 🔥 EDA STEP
    perform_eda(df)
    
    # Features and target
    X = df.drop('target', axis=1)
    y = df['target']
    
    print('Splitting data...')
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print('Scaling features...')
    X_train_scaled, X_test_scaled, scaler = scale_features(X_train, X_test)
    
    print('Performing feature selection...')
    X_train_reduced, X_test_reduced, selector = perform_feature_selection(
        X_train_scaled, y_train, X_test_scaled, method='rfe', n_components=10
    )

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, C=0.8),

        "Random Forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=12,
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            bootstrap=True,
            random_state=42
        ),

        "Decision Tree": DecisionTreeClassifier(
            max_depth=5,
            min_samples_split=10,
            random_state=42
        ),

        "Naive Bayes": GaussianNB(var_smoothing=1e-8)
    }

    results = []
    best_model_name = None
    best_model = None
    best_accuracy = 0
    best_preds = None

    print('\nTraining models...')
    with open(os.path.join(OUTPUTS_DIR, 'accuracy_report.txt'), 'w') as f:
        f.write('Model Evaluation Report\n')
        f.write('='*50 + '\n\n')
        
        for name, model in models.items():
            model.fit(X_train_reduced, y_train)
            preds = model.predict(X_test_reduced)
            
            acc = accuracy_score(y_test, preds)
            prec = precision_score(y_test, preds)
            rec = recall_score(y_test, preds)
            f1 = f1_score(y_test, preds)
            
            f.write(f'[{name}]\n')
            f.write(f'Accuracy : {acc:.4f}\n')
            f.write(f'Precision: {prec:.4f}\n')
            f.write(f'Recall   : {rec:.4f}\n')
            f.write(f'F1 Score : {f1:.4f}\n\n')
            
            results.append((name, acc, prec, rec, f1))
            
            if acc > best_accuracy:
                best_accuracy = acc
                best_model_name = name
                best_model = model
                best_preds = preds
        
        f.write('='*50 + '\n')
        f.write(f'Best Model: {best_model_name} with Accuracy {best_accuracy:.4f}\n')
        
    print(f'Best Model Found: {best_model_name} with Accuracy {best_accuracy:.4f}')
    
    # 📊 MODEL COMPARISON GRAPH
    plot_model_comparison(results)

    print('Saving models and transformers...')
    joblib.dump(best_model, os.path.join(MODELS_DIR, 'heart_model.pkl'))
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'scaler.pkl'))
    joblib.dump(selector, os.path.join(MODELS_DIR, 'selector.pkl'))
    
    print('Generating Confusion Matrix...')
    cm = confusion_matrix(y_test, best_preds)
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['No Disease', 'Disease'], 
                yticklabels=['No Disease', 'Disease'])
    plt.ylabel('Actual')
    plt.xlabel('Predicted')
    plt.title(f'Confusion Matrix - {best_model_name}')
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUTS_DIR, 'confusion_matrix.png'))
    plt.close()
    
    print('\nTraining complete! Check outputs/ folder.')

if __name__ == '__main__':
    train_and_evaluate()