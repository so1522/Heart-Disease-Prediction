import os
import joblib
import numpy as np
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

# ── App Setup ──
# Templates: templates/index.html
# Static:    static/style.css, static/script.js
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# ── Load ML Models ──
MODELS_DIR = 'models/'
try:
    model    = joblib.load(os.path.join(MODELS_DIR, 'heart_model.pkl'))
    scaler   = joblib.load(os.path.join(MODELS_DIR, 'scaler.pkl'))
    selector = joblib.load(os.path.join(MODELS_DIR, 'selector.pkl'))
    print("[✓] Models loaded successfully.")
except Exception as e:
    print(f"[✗] Error loading models: {e}")


# ── Routes ──

@app.route('/')
def index():
    """Serve the frontend interface."""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """
    Accept JSON body with 13 clinical features and return a prediction.

    Expected JSON:
    {
        "age": 57, "sex": 1, "cp": 2, "trestbps": 140, "chol": 241,
        "fbs": 0, "restecg": 1, "thalach": 123, "exang": 1,
        "oldpeak": 0.2, "slope": 1, "ca": 0, "thal": 2
    }

    Returns:
    { "prediction": "Heart Disease Detected" }  or
    { "prediction": "No Heart Disease" }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No input data provided'}), 400

        # Feature order must match training pipeline exactly
        expected_features = [
            'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs',
            'restecg', 'thalach', 'exang', 'oldpeak',
            'slope', 'ca', 'thal'
        ]

        # Extract and validate all features
        features = []
        for feat in expected_features:
            if feat not in data:
                return jsonify({'error': f'Missing feature: {feat}'}), 400
            features.append(float(data[feat]))

        # ── Preprocessing pipeline (matches train.py) ──
        input_array  = np.array([features])          # 1. Raw → array
        scaled_data  = scaler.transform(input_array) # 2. StandardScaler
        reduced_data = selector.transform(scaled_data) # 3. RFE selector

        # ── Predict ──
        pred = model.predict(reduced_data)
        result = "Heart Disease Detected" if pred[0] == 1 else "No Heart Disease"

        return jsonify({'prediction': result}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ── Run ──
if __name__ == '__main__':
    print("[i] Starting CardioScan AI server on http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)