# ⚙️ Predictive Maintenance System v2.0

A production-grade predictive maintenance platform with a real-time HTML/CSS/JS dashboard and FastAPI backend.
<img width="1355" height="619" alt="Dashboard" src="https://github.com/user-attachments/assets/edd7056f-df46-481b-8ccd-fc32434053a6" />


## 🗂 Project Structure

```
pdm-upgraded/
├── src/
│   ├── api/
│   │   ├── main.py          ← FastAPI app (serves dashboard + API)
│   │   ├── schemas.py       ← Pydantic models
│   │   └── routes/
│   │       ├── predict.py   ← /predict/anomaly, /fault, /rul
│   │       ├── alerts.py    ← /alerts CRUD
│   │       └── health.py    ← /health
│   ├── models/              ← ML model classes
│   ├── preprocessing/       ← Feature engineering
│   ├── alerts/              ← Alert engine
│   ├── monitoring/          ← Drift detection
│   └── ingestion/           ← MQTT / OPC-UA / Kafka
├── dashboard/
│   ├── templates/
│   │   └── index.html       ← Main SPA dashboard
│   └── static/
│       ├── css/main.css
│       └── js/app.js
├── training/                ← Model training scripts
├── config/                  ← YAML configs
├── data/                    ← Data directories
├── requirements.txt
└── .env.example
```

## 🚀 Quick Start

### 1. Create virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

> If you get a script execution error, run once:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment

```powershell
copy .env.example .env
```

Edit `.env` and set at minimum:
```
JWT_SECRET=any-random-string-here
```

### 4. Start the server

```powershell
uvicorn src.api.main:app --reload --port 8000
```

### 5. Open the dashboard

Visit: **http://localhost:8000**

API docs: **http://localhost:8000/api/docs**

## 📊 Dashboard Pages

| Page | Description |
|------|-------------|
| **Fleet Overview** | KPI cards, anomaly score timeline, fault distribution donut, 24-machine health heatmap |
| **Machine Detail** | Per-machine vibration, temperature, fault probabilities, RUL forecast |
| **Alert Center** | Critical/warning/info alerts with acknowledge controls |
| **Reports** | 30-day accuracy trends, cost avoidance estimates, CSV export |

## 🔌 API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/predict/anomaly` | LSTM autoencoder anomaly score |
| POST | `/predict/fault` | XGBoost fault classification |
| POST | `/predict/rul` | RUL regression with confidence interval |
| GET  | `/alerts/` | List all alerts |
| POST | `/alerts/{id}/acknowledge` | Acknowledge an alert |
| GET  | `/health/` | System health check |

## 🧠 ML Models

- **Anomaly Detection**: LSTM Autoencoder (unsupervised, reconstruction error)
- **Fault Classification**: XGBoost multi-class (normal / bearing / gearbox / rotor / stator / imbalance)
- **RUL Prediction**: Regression with 90% confidence intervals

## 📦 Optional Services

The app runs without these, but enables full functionality:

| Service | Purpose |
|---------|---------|
| PostgreSQL | Persistent alert/event storage |
| InfluxDB | Time-series sensor data |
| Redis | Caching + pub/sub |
| MQTT Broker | Real-time sensor ingestion |
