# CampusX AI System

An integrated AI-powered monitoring platform that combines IoT environmental monitoring with Insider Threat Detection in a unified dashboard.

## Project Overview

CampusX AI System provides two main monitoring modules:

### 1. IoT Monitoring System
- Simulates IoT sensor readings for multiple devices.
- Monitors environmental parameters.
- Uses Isolation Forest for anomaly detection.
- Displays device status, alerts, and monitoring results.

### 2. Insider Threat Detection
- Analyzes employee behavioral data.
- Uses email activity and psychometric features.
- Applies Isolation Forest for anomaly detection.
- Assigns anomaly scores, priority scores, and risk levels.
- Displays employee risk results through the CampusX dashboard.

## System Architecture

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn
- **Visualization:** Chart.js
- **Data Storage:** CSV files

## Project Structure

```text
CampusX-AI-System/
├── app.py
├── generate_data.py
├── train_model.py
├── check_dataset.py
├── index.html
├── insider-threat.html
├── alerts.html
├── devices.html
├── control-panel.html
├── settings.html
├── script.js
├── style.css
├── dataset/
└── models/
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/RanaElSeddawy/CampusX-AI-System.git
```

2. Open the project folder:

```bash
cd CampusX-AI-System
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate it on Windows:

```bash
.venv\Scripts\activate
```

5. Install the required packages:

```bash
pip install flask flask-cors pandas numpy scikit-learn joblib
```

## Running the Project

Start the Flask server:

```bash
python app.py
```

Open the dashboard:

```text
http://127.0.0.1:5000
```

## Important Notes

- The IoT sensor readings are simulated for demonstration purposes.
- The Insider Threat module uses pre-generated machine learning results.
- An anomaly is an indicator for further investigation, not proof of employee misconduct.
- The two detection modules operate independently and are integrated through the CampusX interface and Flask backend.

## Future Improvements

- Integration with real IoT hardware.
- Database integration.
- Real-time monitoring.
- Enhanced visualization and reporting.
- Improved model evaluation and explainability.

## Disclaimer

This project was developed for educational and research purposes.