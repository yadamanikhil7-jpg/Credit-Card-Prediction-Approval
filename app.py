from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os

app = Flask(__name__)
CORS(app)

# Allow overriding model path via env var for containerization
MODEL_PATH = os.environ.get('MODEL_PATH') or os.path.join(os.path.dirname(__file__), 'model.joblib')

if not os.path.exists(MODEL_PATH):
    raise RuntimeError(f'Model not found at {MODEL_PATH}. Run train_model.py to generate model.joblib')

bundle = joblib.load(MODEL_PATH)
model = bundle['model']
scaler = bundle['scaler']
feature_names = bundle.get('features') or ['age', 'income', 'creditScore', 'loans', 'employed', 'married']


@app.route('/api/predict', methods=['POST'])
def predict():
    data = request.get_json()
    try:
        age = float(data.get('age'))
        income = float(data.get('income'))
        credit = float(data.get('creditScore'))
        loans = float(data.get('loans'))
        employment = data.get('employment')
        married = data.get('married')
    except Exception:
        return jsonify({'error': 'Invalid input format'}), 400

    employed = 0 if employment == 'Unemployed' else 1
    married_flag = 1 if married == 'Yes' else 0

    X = [[age, income, credit, loans, employed, married_flag]]
    Xs = scaler.transform(X)
    prob = float(model.predict_proba(Xs)[0][1])

    # contributions using scaled features and model coefficients
    coefs = model.coef_[0]
    contribs = []
    for name, coef, val in zip(feature_names, coefs, Xs[0]):
        contribs.append({'feature': name, 'contribution': float(coef * val)})

    contribs.sort(key=lambda x: abs(x['contribution']), reverse=True)

    return jsonify({
        'probability': prob,
        'approved': prob >= 0.5,
        'contributions': contribs[:3]
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
