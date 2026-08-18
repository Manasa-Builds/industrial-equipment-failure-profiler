import os
import joblib
import pandas as pd
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Constants from Case Study
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'best_model.pkl')
THRESHOLD = 0.40  # Selected optimal operating threshold from Chapter 8

# Verified Case Study Performance Metrics
CASE_STUDY_METRICS = {
    'model_name': 'Random Forest Classifier',
    'threshold': THRESHOLD,
    'accuracy': '98.30%',
    'precision': '80.36%',
    'recall': '66.18%',
    'f1_score': '72.58%',
    'roc_auc': '0.9721',
    'confusion_matrix': {
        'tn': 1921,
        'fp': 11,
        'fn': 23,
        'tp': 45
    },
    'feature_importances': [
        {'name': 'Torque (Nm)', 'importance': 0.3160, 'percentage': '31.60%'},
        {'name': 'Rotational Speed (rpm)', 'importance': 0.2361, 'percentage': '23.61%'},
        {'name': 'Tool Wear (min)', 'importance': 0.1673, 'percentage': '16.73%'},
        {'name': 'Air Temperature (K)', 'importance': 0.1323, 'percentage': '13.23%'},
        {'name': 'Process Temperature (K)', 'importance': 0.1238, 'percentage': '12.38%'},
        {'name': 'Machine Type L', 'importance': 0.0110, 'percentage': '1.10%'},
        {'name': 'Machine Type M', 'importance': 0.0083, 'percentage': '0.83%'},
        {'name': 'Machine Type H', 'importance': 0.0052, 'percentage': '0.52%'}
    ],
    'comparison_table': [
        {'model': 'Logistic Regression', 'accuracy': '96.75%', 'precision': '63.64%', 'recall': '10.29%', 'f1': '17.72%', 'auc': '0.8994'},
        {'model': 'Decision Tree', 'accuracy': '97.85%', 'precision': '68.66%', 'recall': '67.65%', 'f1': '68.15%', 'auc': '0.8328'},
        {'model': 'Random Forest (@ 0.50)', 'accuracy': '98.15%', 'precision': '89.74%', 'recall': '51.47%', 'f1': '65.42%', 'auc': '0.9721'},
        {'model': 'Random Forest (@ 0.40 - Selected)', 'accuracy': '98.30%', 'precision': '80.36%', 'recall': '66.18%', 'f1': '72.58%', 'auc': '0.9721'}
    ]
}

# Load the trained machine learning pipeline once at startup
try:
    model = joblib.load(MODEL_PATH)
    print(f'[INFO] Successfully loaded model from {MODEL_PATH}')
except Exception as e:
    model = None
    print(f'[ERROR] Failed to load model: {e}')

@app.route('/')
def home():
    return render_template('index.html', data=CASE_STUDY_METRICS)

@app.route('/predict', methods=['POST'])
def predict():
    if model is None:
        return jsonify({
            'success': False,
            'error': 'Model could not be loaded on the server.'
        }), 500

    try:
        data = request.get_json() if request.is_json else request.form.to_dict()

        # Extract and validate input features
        machine_type = str(data.get('type', 'L')).strip().upper()
        if machine_type not in ['L', 'M', 'H']:
            return jsonify({'success': False, 'error': 'Invalid machine type. Must be L, M, or H.'}), 400

        air_temp = float(data.get('air_temperature', 0))
        process_temp = float(data.get('process_temperature', 0))
        rot_speed = float(data.get('rotational_speed', 0))
        torque = float(data.get('torque', 0))
        tool_wear = float(data.get('tool_wear', 0))

        # Basic range validation
        if not (200.0 <= air_temp <= 400.0):
            return jsonify({'success': False, 'error': 'Air temperature out of realistic range (200K - 400K).'}), 400
        if not (200.0 <= process_temp <= 450.0):
            return jsonify({'success': False, 'error': 'Process temperature out of realistic range (200K - 450K).'}), 400
        if not (0.0 <= rot_speed <= 10000.0):
            return jsonify({'success': False, 'error': 'Rotational speed out of realistic range (0 - 10000 rpm).'}), 400
        if not (0.0 <= torque <= 200.0):
            return jsonify({'success': False, 'error': 'Torque out of realistic range (0 - 200 Nm).'}), 400
        if not (0.0 <= tool_wear <= 500.0):
            return jsonify({'success': False, 'error': 'Tool wear out of realistic range (0 - 500 min).'}), 400

        # Construct DataFrame matching the exact input feature format and column names of best_model.pkl
        input_df = pd.DataFrame([{
            'Type': machine_type,
            'Air_Temperature': air_temp,
            'Process_Temperature': process_temp,
            'Rotational_Speed': rot_speed,
            'Torque': torque,
            'Tool_Wear': tool_wear
        }])

        # Calculate failure probability using the trained model
        probabilities = model.predict_proba(input_df)[0]
        failure_proba = float(probabilities[1])
        no_failure_proba = float(probabilities[0])

        # Apply the project's selected decision threshold (0.40)
        prediction = 1 if failure_proba >= THRESHOLD else 0

        # Status and recommendation directly from the case study definitions
        if prediction == 1:
            status_text = 'FAILURE RISK DETECTED'
            status_class = 'danger'
            recommendation = 'Maintenance inspection is recommended based on the predicted failure probability.'
        else:
            status_text = 'NO FAILURE RISK DETECTED'
            status_class = 'success'
            recommendation = 'No immediate failure risk detected by the model under current operating parameters.'

        return jsonify({
            'success': True,
            'prediction': prediction,
            'status': status_text,
            'status_class': status_class,
            'failure_probability': round(failure_proba, 4),
            'failure_probability_percent': f'{failure_proba * 100:.2f}%',
            'no_failure_probability_percent': f'{no_failure_proba * 100:.2f}%',
            'threshold': THRESHOLD,
            'recommendation': recommendation,
            'inputs': {
                'Type': machine_type,
                'Air_Temperature': air_temp,
                'Process_Temperature': process_temp,
                'Rotational_Speed': rot_speed,
                'Torque': torque,
                'Tool_Wear': tool_wear
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Prediction error: {str(e)}'
        }), 500

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'threshold': THRESHOLD
    })

if __name__ == '__main__':
    # Local development server
    port = int(os.environ.get('PORT', 5000))
    app.run(host='127.0.0.1', port=port, debug=True)
