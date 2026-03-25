import os
import joblib
import numpy as np
import warnings

warnings.filterwarnings('ignore')

MODELS_DIR = '../models/'

def load_models():
    model_path = os.path.join(MODELS_DIR, 'heart_model.pkl')
    scaler_path = os.path.join(MODELS_DIR, 'scaler.pkl')
    selector_path = os.path.join(MODELS_DIR, 'selector.pkl')
    
    if not os.path.exists(model_path) or not os.path.exists(scaler_path) or not os.path.exists(selector_path):
        raise FileNotFoundError("Model files not found. Please run train.py first.")
        
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    selector = joblib.load(selector_path)
    
    return model, scaler, selector

def predict_heart_disease(input_data):
    model, scaler, selector = load_models()
    
    input_array = np.array([input_data], dtype=float)
    scaled_data = scaler.transform(input_array)
    reduced_data = selector.transform(scaled_data)
    
    pred = model.predict(reduced_data)
    prob = model.predict_proba(reduced_data)[0][1]  # probability of disease
    
    if pred[0] == 1:
        return f'⚠️ Heart Disease Detected (Risk: {prob:.2f})'
    else:
        return f'✅ No Heart Disease (Risk: {prob:.2f})'

# ------------------ MAIN ------------------

if __name__ == '__main__':
    print('=== Heart Disease Prediction System ===\n')
    
    # 🔥 Multiple Test Examples
    examples = [
        [57, 1, 2, 140, 241, 0, 1, 123, 1, 0.2, 1, 0, 2],  
        [45, 0, 1, 120, 200, 0, 1, 150, 0, 0.0, 2, 0, 2],  
        [63, 1, 3, 150, 280, 1, 0, 110, 1, 1.5, 0, 2, 3],  
        [50, 1, 0, 130, 250, 0, 1, 170, 0, 0.5, 2, 0, 2]   
    ]

    print("🔍 Running Sample Predictions:\n")
    for i, sample in enumerate(examples, 1):
        result = predict_heart_disease(sample)
        print(f'Example {i}: {sample}')
        print(f'Prediction: {result}\n')

    # 🔄 Interactive mode (loop)
    while True:
        choice = input('Do you want to enter your own patient data? (y/n): ').lower().strip()
        
        if choice == 'n':
            print("Exiting... 👋")
            break
        
        elif choice == 'y':
            print('\nEnter 13 features separated by commas:')
            print('Format:')
            print('age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal\n')
            
            user_input = input('> ')
            
            try:
                features = [float(x.strip()) for x in user_input.split(',')]
                
                if len(features) != 13:
                    print(f'❌ Error: Expected 13 features, got {len(features)}\n')
                    continue
                
                result = predict_heart_disease(features)
                print(f'\n🎯 Prediction: {result}\n')
            
            except Exception as e:
                print(f'❌ Invalid input: {e}\n')
        
        else:
            print("Please enter 'y' or 'n'\n")