<div align="center">

# Ripple 🌊

**Satellite-Based Lake Monitoring & ML-Assisted Encroachment Detection**

![Next.js](https://img.shields.io/badge/Next.js-frontend-000000?logo=nextdotjs&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white)
![PostGIS](https://img.shields.io/badge/PostgreSQL%20%2B%20PostGIS-database-4169E1?logo=postgresql&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Random%20Forest-scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![Sentinel-2](https://img.shields.io/badge/Satellite-Sentinel--2-2E8B57)

*Our mission: make lake monitoring more accessible, systematic, and data-driven through satellite technology and machine learning.*

[The Problem](#-the-problem) •
[Our Solution](#-our-solution) •
[How It Works](#️-how-it-works) •
[Machine Learning](#-machine-learning) •
[Key Features](#️-key-features) •
[Tech Stack](#️-technology-stack) •
[Architecture](#️-system-architecture) •
[Getting Started](#-getting-started) •
[Responsible Use](#-responsible-use)

</div>

---

## Overview

Ripple is a geospatial intelligence platform designed to monitor lakes using satellite imagery, detect changes in water bodies, and identify potential land-use changes through machine learning. Focused initially on Karnataka, India, it combines satellite-based water monitoring, geospatial analysis, machine learning, and interactive dashboards to help citizens and authorities understand changes affecting lakes.

## 🌍 The Problem

Lakes are essential for water security, biodiversity, and environmental sustainability. However, they face increasing challenges:

- Shrinking water bodies and changing water boundaries.
- Unauthorized construction and potential encroachment.
- Changes in surrounding land use.
- Limited continuous monitoring.
- Time-consuming manual inspection and reporting.

Traditional monitoring methods make it difficult to identify and investigate changes across multiple lakes. Ripple aims to address these challenges through satellite observations and automated geospatial analysis.

## 💡 Our Solution

Ripple provides a centralized platform to:

- Monitor multiple lakes through satellite observations.
- Compare historical and recent water boundaries.
- Calculate water loss, water gain, and persistent water areas.
- Classify land-use changes using machine learning.
- Identify potential encroachment candidates.
- Visualize geospatial results on interactive maps.
- Allow citizens to submit environmental reports.
- Help officers review detections and make informed decisions.

## ⚙️ How It Works

```mermaid
flowchart TD
    A[Sentinel-2 Satellite Imagery] --> B[Satellite Data Processing]
    B --> C[Spectral Index Calculation]
    C --> D[Water Extraction]
    D --> E[Temporal Change Detection]
    E --> F[Changed Area Identification]
    F --> G[Machine Learning Classification]
    G --> H[Potential Encroachment Candidates]
    H --> I[Officer Verification]
    I --> J[Ripple Dashboard and Reports]
```

1. **Satellite Data Collection** — Sentinel-2 multispectral imagery provides historical and recent observations of lakes.
2. **Geospatial Analysis** — spectral indices distinguish water, vegetation, built-up surfaces, and bare soil.
3. **Water Change Detection** — historical and recent water boundaries are compared to calculate historical water extent, recent water extent, gross water loss, gross water gain, persistent water, and net water-area change.
4. **Machine Learning** — a Random Forest classification pipeline uses satellite spectral information and derived indices to classify land-cover changes.
5. **Potential Encroachment Identification** — areas showing historical water loss and suspicious land-use changes are highlighted as candidates for further investigation.
6. **Visualization and Reporting** — results are presented through interactive maps, monitoring dashboards, and downloadable reports.

## 🧠 Machine Learning

Machine learning is a core component of Ripple. The platform uses a **Random Forest classifier** as its initial land-use classification model.

### Spectral Features

| Feature | Purpose |
|---|---|
| MNDWI | Water surface identification |
| NDVI | Vegetation identification |
| NDBI | Built-up surface screening |
| BSI | Bare-soil identification |
| Sentinel-2 bands | Spectral classification features |

### Classification Categories

- Water
- Built-up / Impervious surface
- Vegetation
- Bare soil
- Other / Uncertain

### Candidate Detection Workflow

1. Identify areas that were historically classified as water.
2. Detect areas where water is absent in a later observation.
3. Classify the changed land using machine learning.
4. Examine built-up and other suspicious classifications.
5. Generate candidate polygons with supporting evidence and confidence information.
6. Present candidates for officer review.

> **Important:** Machine learning predictions are preliminary indicators, not legal proof of encroachment. NDBI alone cannot establish construction or illegal occupation. Human verification and official records are necessary. The platform distinguishes between an implemented ML pipeline and a model that has been trained and validated using real labeled data.

## 🗺️ Key Features

**Lake Monitoring Dashboard**
- Overview of registered lakes
- Monitoring and analysis status
- Water-area change summaries
- Recent monitoring activity

**Lake Directory**
- Multi-lake management
- Search and filtering
- District and location information
- Individual lake monitoring pages

**Satellite Comparison**
- Historical and recent observations
- Water extent visualization
- Water-loss and water-gain polygons
- Persistent-water analysis
- Satellite observation metadata

**ML-Assisted Encroachment Detection**
- Land-use classification
- Candidate change identification
- Confidence and supporting indicators
- Candidate area and geospatial location

**Citizen Reporting**
- Submit environmental reports
- Select a lake
- Add location information
- Upload supporting photographs
- Track report status

**Officer Portal**
- Review potential encroachment candidates
- Examine satellite evidence
- Review citizen reports
- Record decisions and observations
- Request field verification

**PDF Reports**
- Lake information
- Satellite observation details
- Water-area measurements
- Geospatial findings
- Candidate detection summaries
- Methodology and limitations

## 🛠️ Technology Stack

**Frontend**
- Next.js, React, TypeScript
- Tailwind CSS
- Leaflet / React Leaflet (interactive maps)
- Recharts (charts)

**Backend**
- Python, FastAPI
- SQLAlchemy, Pydantic

**Database**
- PostgreSQL + PostGIS

**Geospatial Processing**
- Sentinel-2
- Rasterio, GeoPandas, Shapely, NumPy

**Machine Learning**
- Scikit-learn, Random Forest
- Model training, evaluation, serialization, and inference

**Development and Deployment**
- Docker, Docker Compose
- Git and GitHub

## 🏗️ System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend"]
        UI[Next.js Application]
        MAP[Interactive Leaflet Maps]
        CITIZEN[Citizen Reporting]
        OFFICER[Officer Portal]
    end

    subgraph Server["Backend"]
        API[FastAPI REST API]
        AUTH[Authentication and Authorization]
        SERVICES[Application Services]
    end

    subgraph Intelligence["Geospatial and ML Engine"]
        SAT[Satellite Ingestion]
        GEO[Geospatial Processing]
        CHANGE[Water Change Detection]
        ML[Random Forest Classification]
    end

    subgraph Storage["Data Layer"]
        DB[(PostgreSQL + PostGIS)]
        FILES[Raster and GeoJSON Storage]
    end

    UI --> API
    MAP --> API
    CITIZEN --> API
    OFFICER --> API
    API --> AUTH
    API --> SERVICES
    SERVICES --> DB
    SERVICES --> FILES
    SERVICES --> GEO
    SAT --> GEO
    GEO --> CHANGE
    CHANGE --> ML
    ML --> DB
```

## 🚀 Getting Started

### Prerequisites

- Git
- Docker Desktop
- Docker Compose
- A terminal such as PowerShell

### 1. Clone the repository

```bash
git clone https://github.com/Shibanhafiz/Ripple.git
cd Ripple
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the required environment variables in `.env`. Do not commit real credentials, secret keys, or passwords.

### 3. Start the application

```bash
docker compose up --build -d
```

### 4. Run database migrations

```bash
docker compose exec backend alembic upgrade head
```

### 5. Seed demonstration data

```bash
docker compose exec backend python /database/seeds/seed.py
```

### 6. Access Ripple

Once the containers start successfully:

| Service | URL |
|---|---|
| Frontend | `http://localhost:3010` |
| Backend API | `http://localhost:8010` |
| API Documentation | `http://localhost:8010/docs` |
| PostgreSQL | `localhost:5433` |

### Useful commands

```bash
docker compose ps          # check container status
docker compose logs -f     # view application logs
docker compose down        # stop the application
```

To stop containers without deleting persistent database volumes, do not use the `-v` option.

## 🧪 Machine Learning Methodology

Ripple uses a configurable machine learning pipeline, with Random Forest as the initial classifier. The pipeline supports:

- Feature preprocessing
- Labeled training samples
- Model training
- Model serialization
- Prediction and inference
- Model version tracking
- Evaluation using precision, recall, F1-score, and confusion matrices

Real-world model performance depends on the availability and quality of labeled satellite training data. **Demonstration data must not be interpreted as verified environmental observations.**

## 🛰️ Data and Scientific Considerations

Ripple uses Sentinel-2 observations for multispectral water and land monitoring.

**Resolution limitation:** Sentinel-2 Band 11 (SWIR1) has a native spatial resolution of 20 metres. Since MNDWI uses SWIR1, its effective multispectral resolution is 20 metres, even if the resulting raster is resampled to a 10-metre grid — resampling does not create additional spatial information.

**Observation dates:** satellite comparison dates must represent actual satellite acquisition dates, not database creation timestamps.

**Water change interpretation:** water loss does not automatically indicate encroachment. Seasonal variation, rainfall, drought, image quality, and other environmental factors can affect water extent.

**Boundary accuracy:** official lake boundaries should be distinguished from approximate citizen-submitted locations — a citizen pin-drop circle is not an official statutory lake buffer.

## 🔐 Responsible Use

Ripple is designed as an environmental monitoring and decision-support platform, not a source of legal determinations:

- Automated classifications are not legal determinations.
- Potential encroachment candidates require human investigation.
- Satellite data quality and uncertainty must be communicated.
- Official boundaries and records should be used for legal verification.
- Model predictions should retain their supporting data and provenance.

## 🎯 Project Goals

- Improve lake monitoring through satellite technology.
- Make water-area changes easier to identify.
- Support early identification of suspicious land-use changes.
- Connect citizen reporting with officer review.
- Provide a scalable foundation for monitoring lakes across Karnataka.

## 🔮 Future Improvements

- Expand monitoring to more lakes and districts.
- Integrate additional satellite data sources.
- Improve ML classification using verified labeled datasets.
- Incorporate historical multi-year observations.
- Improve cloud and shadow handling.
- Add field-verification workflows.
- Introduce feedback-based model improvement.
- Support additional environmental monitoring indicators.

## 👥 Contributors

Developed as a collaborative project focused on geospatial technology, machine learning, and environmental monitoring.

**Repository:** [Shibanhafiz/Ripple](https://github.com/Shibanhafiz/Ripple)

## 📄 License

No license has been chosen yet. Choose and add an appropriate open-source license before distributing the project.

## Limitations of this README

- No API endpoint list, request/response schemas, or data model (ER diagram) are included — the source material didn't document specific routes or the backend's actual SQLAlchemy models, so these weren't guessed.
- No test/CI instructions are included, since none were documented in the source material.
- All architecture and workflow diagrams reflect the platform's *designed* structure as described; they weren't verified against the actual source code (which wasn't available at generation time).

---

<p align="center">
  <b>Ripple — Monitoring Lakes. Understanding Change. Protecting Water.</b>
</p>

---

## Implementation documentation

The runnable implementation (source structure, API reference, geospatial and ML methodology, database and deployment guides) is documented in [docs/IMPLEMENTATION.md](docs/IMPLEMENTATION.md) and the `docs/` folder.
