TrustFlood
Trust-Aware Flood Prediction and Dam Cascade Intelligence for Tamil Nadu
BuildSprint 2026 Project Documentation
GitHub: https://github.com/Manishadevaraj-07/TrustFlood

1. Project Overview
TrustFlood is a trust-aware flood monitoring, prediction, and decision-support platform designed around a network of 20 dams in Tamil Nadu. It combines reservoir and sensor telemetry, validation, a deterministic Trust Score, trust-weighted feature generation, and a trained Random Forest machine-learning model to estimate flood risk.
The central idea is simple: sensor data should not automatically be treated as equally reliable. TrustFlood evaluates incoming telemetry before allowing it to influence the prediction pipeline.
2. Problem Statement
Flood-risk prediction depends on telemetry such as reservoir storage, water level, inflow, release, rainfall, sensor observations, freshness, and historical behaviour. Real-world telemetry can contain noise, abnormal values, stale observations, missing information, or sensor inconsistencies.
TrustFlood places a trust-aware validation layer between raw telemetry and machine-learning inference so unreliable measurements have less influence on the final prediction.
3. Solution and End-to-End Flow
Raw Dam / Sensor Telemetry
          |
          v
    Data Validation
          |
          v
      Trust Engine
          |
          v
    Trust Score (0-100)
          |
          v
 Trust-Weighted Features
          |
          v
   Random Forest Model
          |
          v
   Flood Risk Prediction
          |
          v
Operational Recommendation
          |
          +-------------------+
          |         |         |
          v         v         v
       Dashboard  Alerts    Reports
4. Trust Engine
The Trust Engine is the core differentiator of TrustFlood. A deterministic Trust Score from 0 to 100 is calculated using implementation factors including schema bounds, rate of change, cross-sensor agreement, temporal consistency, freshness, and history.
4.1 Trust Weight
Trust Weight (w) = Trust Score / 100
The implementation applies a low-trust cutoff: the trust weight drops to zero when the score is below the configured minimum trust threshold.
4.2 Trust-Weighted Feature
Feature Value = (w * Raw Value) + ((1 - w) * Baseline Value)
Highly trusted measurements retain more of their raw value. Low-trust measurements are damped toward a safer baseline before model inference.
5. Machine-Learning Pipeline
1.	Collect or generate reservoir and sensor telemetry.
2.	Validate incoming observations.
3.	Calculate the deterministic Trust Score.
4.	Convert the Trust Score into a trust weight.
5.	Generate trust-weighted model features.
6.	Run the trained Random Forest inference.
7.	Decode the model output into a flood-risk result.
8.	Present prediction and supporting information in the frontend.
Model assets are stored in backend/app/ml_model/. The repository contains flood_risk_rf.joblib, flood_rf_model.pkl, label_encoder.joblib, feature_columns.json, feature_importance.json, and train.py.
6. 20-Dam Network and Cascade Intelligence
TrustFlood provides a statewide view of 20 monitored dams. Users can inspect individual reservoirs, telemetry, trust information, prediction, alerts, and reports. The Predict page also provides upstream cascade routing information, including the Mettur-related cascade demonstration implemented in the application.
7. Application Modules
Module	Purpose	Key capabilities
Dashboard	Statewide overview	20 dam cards, storage gauges, live inflow/release, freshness and risk indicators
Map	Geographic situational awareness	20 dam markers, OpenStreetMap, tooltips, popups, station panel, Fit All Dams
Predict	Dam-level analysis	Dam selector, Random Forest prediction narrative, cascade routing, simulator
Alerts	Operational warning view	Multi-dam alert cards and emergency protocols
Reports	Observation/audit view	Statewide observation log and PDF export capability

8. Dashboard
The Dashboard provides the operational overview of the monitored network with dam cards, storage information, live inflow/release, freshness indicators, and risk information.
9. Map
The Map uses Leaflet and OpenStreetMap tiles to display the 20 monitored dam stations with risk status, tooltips, clickable popups, and a station panel.
10. Predict
The Predict page lets users select a dam, inspect the flood-risk result and prediction narrative, review trust information, view upstream cascade routing, and demonstrate fault injection.
11. Alerts
The Alerts page presents multi-dam flood alert cards and emergency protocols, converting prediction conditions into an operational warning view.
12. Reports
The Reports page provides a statewide observation and audit-style view with PDF export capability.
13. Fault-Injection Demonstration
Normal telemetry -> Higher trust -> Trust-weighted features -> Prediction

Fault injected -> Validation -> Reduced trust -> Trust-weighted features -> Prediction
The simulator is intended to make the effect of unreliable telemetry visible during a live demonstration.
14. SkillPatch Integration
TrustFlood includes the SkillPatch skill api-health-monitoring. It is stored at skills/api-health-monitoring/SKILL.md. The repository also contains the pydantic-models-py skill and its asset template.
15. Technology Stack
Layer	Technologies
Frontend	React 18, TypeScript, Vite, React Router, Tailwind CSS
Visualization	Leaflet, React-Leaflet, Recharts
HTTP/API	Axios, FastAPI
Backend	Python, FastAPI, Uvicorn, Pydantic
Database	SQLite
Machine Learning	Scikit-Learn Random Forest, Joblib
Data/Integration	AGRISNET-related reservoir service, internal data connector
Testing	Pytest, Vitest
Development	Git, GitHub, LatentCode, SkillPatch

16. Project Structure
TrustFlood/
├── backend/
│   ├── app/
│   │   ├── api/ (dams.py, health.py, sensors.py)
│   │   ├── config/ (reservoir_config.py, reservoir_network.py)
│   │   ├── db/ (database.py)
│   │   ├── ml_model/ (model assets, train.py)
│   │   ├── models/ (sensor.py)
│   │   ├── schemas/ (sensor.py)
│   │   ├── services/
│   │   │   ├── agrisnet_service.py
│   │   │   ├── data_connector.py
│   │   │   ├── ml_inference.py
│   │   │   └── trust_engine.py
│   │   └── main.py
│   ├── tests/ (test_api.py, test_trust_engine.py)
│   ├── requirements.txt
│   └── trustflood.db
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── assets/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
├── simulator/run_simulation.py
├── skills/
│   ├── api-health-monitoring/SKILL.md
│   └── pydantic-models-py/SKILL.md
├── verify.py
├── README.md
└── .gitignore
17. Backend Dependencies
•	FastAPI
•	Uvicorn
•	SQLAlchemy
•	Pydantic
•	Pydantic Settings
•	Scikit-Learn
•	NumPy
•	Pytest
•	Requests
•	BeautifulSoup
•	Joblib
•	Pandas
18. Frontend Scripts
npm run dev
npm run build
npm run preview
npm run test
19. Prerequisites
•	Python 3.10+ recommended
•	Node.js and npm
•	Git
•	Internet connectivity for external map/data services where applicable
20. Installation
git clone https://github.com/Manishadevaraj-07/TrustFlood.git
cd TrustFlood
21. Backend Setup
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
The backend entry point is backend/app/main.py. The SQLite database is backend/trustflood.db.
22. Frontend Setup
cd frontend
npm install
npm run dev
Use the exact local URL printed by Vite. In the current development setup, the application was opened at:
http://localhost:3000
23. Run the Complete Application
Terminal 1 - Backend
cd TrustFlood\backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
Terminal 2 - Frontend
cd TrustFlood\frontend
npm install
npm run dev
Open the local Vite address after the frontend starts.
24. Simulator
python simulator/run_simulation.py
25. Testing
Backend
cd backend
python -m pytest
Frontend
cd frontend
npm run test
Frontend production build
npm run build
Project verification
cd ..
python verify.py
26. Verified Build Status
Check	Recorded result
Backend Pytest	12 tests passed
Frontend Vitest	2 tests passed
Frontend Build	Completed with zero errors

27. API Overview
The project development report identified API routes for dam listing, individual dam information, prediction, system status, and sensor-related functionality.
/api/v1/dams
/api/v1/dams/{dam_id}
/api/v1/dams/{dam_id}/prediction
/api/v1/status
28. Typical User Workflow
9.	Open Dashboard and review the 20-dam overview.
10.	Open Map and inspect geographic station locations.
11.	Select a dam and inspect telemetry and trust information.
12.	Open Predict and view the Random Forest result.
13.	Inspect upstream cascade information where applicable.
14.	Use the simulator for a fault-injection demonstration.
15.	Open Alerts to review operational warnings.
16.	Open Reports to review observations and export capability.
29. Recommended 2-Minute Demo
0:00-0:20  Problem + TrustFlood concept
0:20-0:40  Dashboard: 20-dam network
0:40-0:55  Map: geographic network
0:55-1:15  Predict: Trust Score + Random Forest result
1:15-1:35  Fault injection: unreliable telemetry
1:35-1:50  Alerts
1:50-2:00  Reports + innovation statement
30. System Architecture
Dam / Sensor Telemetry
        |
        v
Data Connector / Reservoir Service
        |
        v
Data Validation
        |
        v
Trust Engine
(Trust Score 0-100)
        |
        v
Trust-Weighted Features
        |
        v
Random Forest ML
        |
        v
Flood Risk Prediction
        |
   +----+----+----+
   |         |    |
Dashboard  Alerts Reports
   |
   v
  Map
   |
   v
 Predict
31. Key Innovation
•	Explicitly models sensor-data trustworthiness before ML inference.
•	Combines deterministic trust evaluation with Random Forest inference.
•	Supports a network of 20 dams rather than one isolated reservoir.
•	Combines prediction with map, cascade intelligence, alerts, and reports.
•	Includes fault injection for a clear live demonstration.
•	Includes SkillPatch integration for the BuildSprint category.
32. Responsible Use
TrustFlood is a BuildSprint 2026 technical prototype and decision-support demonstration. It is not a replacement for official government flood warnings, reservoir operating instructions, emergency-management systems, or decisions made by authorized authorities.
33. Future Scope
•	Broader official live telemetry integration
•	Real-time rainfall and weather integration
•	Advanced temporal flood forecasting
•	More detailed sensor-fault classification
•	Downstream inundation and impact modelling
•	Automated emergency communication workflows
•	NGO and emergency-response coordination
•	Mobile notification support
•	Expanded reservoir coverage
•	Continuous model improvement using validated historical telemetry
•	Production-grade authentication, observability, and deployment
34. BuildSprint Submission Checklist
•	Public GitHub repository: https://github.com/Manishadevaraj-07/TrustFlood
•	Working technical demo
•	Complete README/project documentation
•	Maximum 2-minute demo video
•	LatentCode transcript exported using /export
•	Demo video and transcripts in a shareable Google Drive folder
•	Test the Drive link in a private/incognito browser
•	Build-in-public post/link if used
•	SkillPatch integration included in repository
35. Final Project Statement
TrustFlood transforms flood prediction from a simple sensor-to-model pipeline into a trust-aware decision-support system. It validates telemetry, quantifies data trust, incorporates trust into machine-learning features, predicts flood risk using a Random Forest model, and presents the result through Dashboard, Map, Predict, Alerts, and Reports views.
Trust the data. Predict with confidence. Protect downstream communities.
