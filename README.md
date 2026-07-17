# Credit Card Approval Demo

This repository contains a small demo that predicts credit card approval.

Frontend: static HTML/CSS/JS in the repo root.

Backend: simple Flask API that loads a trained logistic regression model and returns probabilities.

Quick start (Windows / PowerShell):

1. Create a Python virtual environment and install dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Train the demo model (creates `model.joblib`):

```powershell
python train_model.py
```

3. Run the server:

```powershell
python app.py
```

4. Serve the frontend (in a separate terminal):

```powershell
# from the project folder
python -m http.server 8000
```

5. Open `http://localhost:8000` in your browser and use the form. The frontend will call `http://localhost:5000/api/predict`.

Notes:
- The training script generates synthetic data for demo purposes. Replace with your dataset and retrain for production use.
- For production, secure the API, validate inputs server-side, and host the frontend/backend appropriately.

Docker usage:

1. Build and run the API service only:

```powershell
docker compose up --build web
```

2. To train a model inside the container using a local CSV, place `dataset.csv` in a `data` folder and run the trainer:

```powershell
# dataset must be at ./data/dataset.csv and contain a 'target' column by default
docker compose run --rm trainer
```

After the trainer finishes it writes `/app/model.joblib` which the `web` service will load (restart the `web` service if running).

3. To run both services (trainer will expect ./data/dataset.csv):

```powershell
docker compose up --build
```

Notes on dataset:
- The trainer accepts `--data` and `--target` flags. If no dataset is provided it trains on synthetic data.
- Columns must be numeric or preprocessed; modify `train_model.py` to include custom feature engineering if needed.