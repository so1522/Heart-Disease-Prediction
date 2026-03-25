# Heart Disease Prediction

This is a complete, professional Machine Learning project predicting whether a patient has heart disease based on their medical features.

## Directory Structure
```
Heart-Disease-Prediction/
├── data/
│   └── heart_disease_data.csv    # The core dataset
├── models/
│   ├── heart_model.pkl           # The best trained model
│   ├── scaler.pkl                # Standard Scaler for inference
│   └── selector.pkl              # Feature Selector (RFE/PCA)
├── notebooks/
│   └── heart_analysis.ipynb      # Cleaned EDA & Visualizations
├── src/
│   ├── preprocessing.py          # Modular preprocessing logic
│   ├── train.py                  # Script for training models
│   └── predict.py                # Script for prediction
└── outputs/
    ├── accuracy_report.txt       # Comparison of the models
    └── confusion_matrix.png      # Confusion matrix visual of the best model
```

## Dataset
The dataset contains 13 clinical features for each patient:
1. `age`: Patient Age  
2. `sex`: Gender (1 = male; 0 = female)  
3. `cp`: Chest pain type (0-3)  
4. `trestbps`: Resting blood pressure (in mm Hg)  
5. `chol`: Serum cholestoral in mg/dl  
6. `fbs`: Fasting blood sugar > 120 mg/dl (1 = true; 0 = false)  
7. `restecg`: Resting electrocardiographic results (0-2)  
8. `thalach`: Maximum heart rate achieved  
9. `exang`: Exercise induced angina (1 = yes; 0 = no)  
10. `oldpeak`: ST depression induced by exercise relative to rest  
11. `slope`: The slope of the peak exercise ST segment  
12. `ca`: Number of major vessels (0-3) colored by flourosopy  
13. `thal`: (1 = Normal; 2 = Fixed defect; 3 = Reversible defect)

**Target Variable:**  
* `1` = Heart Disease Detected  
* `0` = No Heart Disease  

## Models Evaluated
- Logistic Regression
- Decision Tree
- Random Forest
- Naive Bayes

*Random Forest typically achieves the best results after handling data scaling and feature selection correctly.* 
All metrics including Accuracy, Precision, Recall, and F1 Score can be found in `outputs/accuracy_report.txt`.

## How to Run

### 1. Training the Model
To re-train the models, evaluate them, and save the best artifacts, run:
```bash
cd src
python train.py
```
This script prevents data leakage by applying train-test splits prior to scale fitting, generates the models & transformers inside the `models/` directory, and outputs evaluation files into the `outputs/` folder.

### 2. Making Predictions
To make a prediction based on real or simulated patient data using the trained artifacts:
```bash
cd src
python predict.py
```

#### Example Output:
```
--- Heart Disease Prediction ---
Running default example: [57, 1, 2, 140, 241, 0, 1, 123, 1, 0.2, 1, 0, 2]
Prediction: Heart Disease Detected

Would you like to enter your own patient data? (y/n): y
Please enter the 13 features separated by commas:
Features: age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal
> 61, 0, 0, 130, 330, 0, 0, 169, 0, 0.0, 2, 0, 2

Prediction for your input: No Heart Disease
```
