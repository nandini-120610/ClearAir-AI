# 🌿 ClearAir AI – Smart Winter Activity Planner

**Breathe Better. Live Better.**

ClearAir AI is a smart air-quality and weather-based activity planning application designed to help people make informed decisions before participating in outdoor activities during the winter season.

## 🚀 Live Demo

**Frontend:** https://clearair-ai-1-enp0.onrender.com

**Backend:** https://clearair-ai-g0j9.onrender.com

## 🎯 Problem Statement

Air pollution and changing weather conditions can affect outdoor activities, especially during winter. People may not know whether conditions are suitable for outdoor sports, walking, running, or cycling.

ClearAir AI helps users understand available air-quality and weather information and provides activity-related guidance.

## 💡 Our Solution

Users can enter a city, select an outdoor activity, and view an air-quality report, pollutant levels, weather conditions, and smart recommendations.

## ✨ Key Features

- City-based air-quality lookup.
- Air Quality Index (AQI) information.
- PM2.5, PM10, and ozone levels.
- Weather information including temperature, humidity, and wind speed.
- Activity-based recommendations.
- Live, cached, and demo data status indicators.
- Responsive web interface.

## 🛠️ Technology Stack

**Frontend**
- React
- Vite
- CSS

**Backend**
- Python
- FastAPI
- Open-Meteo APIs

**Deployment**
- Render (Frontend and Backend hosting)

**AWS Tools**
- AWS SAM CLI
- AWS Lambda handler
- Amazon API Gateway template

## ☁️ AWS Integration

The project includes an AWS SAM application structure with a Python 3.13 Lambda handler and an API Gateway endpoint definition.

The SAM application was built and validated locally. The Lambda handler was also tested locally using Python.

AWS cloud deployment is currently pending due to an account-level service-access restriction. Render is currently used to host the public application.

## 🏗️ Project Structure

```text
ClearAir-AI/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   └── package.json
│
├── backend/
│   ├── main.py
│   └── requirements.txt
│
├── aws-sam/
│   └── clearair-sam/
│       ├── hello_world/
│       ├── events/
│       └── template.yaml
│
└── README.md
```

## ▶️ Run Locally

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Backend runs at: http://127.0.0.1:8000

### Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: http://localhost:5173

## 📊 Data Transparency

ClearAir AI distinguishes between live, cached, and demonstration data.

- **Live Data:** Information successfully retrieved from the data provider.
- **Cached Data:** Previously retrieved information that may be outdated.
- **Demo Data:** Illustrative sample values, not real-time measurements.

Demo values must not be used for real-world health decisions. Users should check official local air-quality advisories.

## 🌍 Future Scope

- Integration with additional air-quality monitoring stations.
- Campus-level air-quality comparisons.
- Improved location-based activity planning.
- AWS cloud deployment after account access is restored.
- More personalized outdoor activity recommendations.

## 🏆 Hackathon

Built for **Amazon Winter Hacks 2026**.

## 👥 Team

Developed by a two-member team.

## 📄 License

This project is developed for educational and hackathon purposes.
