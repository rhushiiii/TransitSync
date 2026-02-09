# TransitSync

Real-time multimodal public transport coordination system that minimizes missed connections between metro, bus, and last-mile services.

![TransitSync](https://img.shields.io/badge/TransitSync-v1.0.0-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green) ![React](https://img.shields.io/badge/React-18.2-blue) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)

## Features

- **Multimodal Route Planning**: Find optimal routes across metro, bus, and last-mile services
- **Real-time Updates**: WebSocket-based live delay and disruption updates
- **Missed Connection Prediction**: AI-powered prediction of transfer failures
- **Interactive Network Map**: Visualize the entire transit network with Leaflet
- **Admin Simulator**: Test delays and disruptions in real-time
- **Dynamic Rerouting**: Automatic reroute suggestions when disruptions occur

## Tech Stack

### Backend
- FastAPI (Python 3.11+)
- PostgreSQL
- SQLAlchemy ORM
- NetworkX (graph algorithms)
- WebSockets

### Frontend
- React 18 + Vite
- React Router
- Leaflet Maps
- WebSocket (real-time updates)

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or Docker)

### Option 1: Docker Compose (Recommended)

```bash
# Clone and start
docker-compose up --build

# Access:
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# Swagger Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy env file
copy .env.example .env
# Update DATABASE_URL in .env

# Run server
uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Copy env file
copy .env.example .env

# Run dev server
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ingest` | Ingest transport data |
| POST | `/plan-route` | Plan multimodal route |
| POST | `/predict-miss` | Predict missed connection |
| GET | `/network` | Get full transport network |
| GET | `/alerts` | Get active alerts |
| POST | `/alerts/inject-delay` | Inject delay (admin) |
| POST | `/alerts/inject-disruption` | Inject disruption (admin) |
| GET | `/stations` | Get all stations |
| GET | `/routes` | Get all routes |
| WS | `/ws` | WebSocket for real-time updates |

## Demo Steps

1. **Start the application** using Docker Compose or manual setup

2. **Open the frontend** at http://localhost:5173

3. **Plan a Route**:
   - Select "Central Station" as origin
   - Select "Airport Terminal" as destination
   - Click "Find Route"
   - View multimodal route with ETAs

4. **View Network Map**:
   - Navigate to Network Map page
   - See all stations and routes
   - Filter by transport mode

5. **Inject a Delay**:
   - Go to Admin Simulator
   - Click "Random Delay Event"
   - Watch WebSocket feed for real-time update

6. **Trigger Disruption**:
   - Select a route (e.g., METRO-BLUE)
   - Click "Trigger Disruption"
   - Navigate to Alerts page to see the alert

7. **Observe Rerouting**:
   - Plan a route affected by disruption
   - See warnings and alternative suggestions

## Deployment

### Backend (Render)

1. Create new Web Service on Render
2. Connect GitHub repository
3. Set environment variables:
   - `DATABASE_URL`: Your PostgreSQL URL
   - `CORS_ORIGINS`: Frontend URL
4. Deploy

### Frontend (Vercel)

1. Import project to Vercel
2. Set environment variables:
   - `VITE_API_URL`: Backend URL
   - `VITE_WS_URL`: WebSocket URL
3. Deploy

## Project Structure

```
transitsync/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app
│   │   ├── config.py            # Settings
│   │   ├── database.py          # PostgreSQL
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── routers/             # API endpoints
│   │   ├── services/            # Business logic
│   │   │   ├── graph_builder.py # Network graph
│   │   │   ├── pathfinder.py    # Dijkstra
│   │   │   ├── predictor.py     # Miss prediction
│   │   │   └── simulator.py     # Data generator
│   │   └── websocket/           # Real-time
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   ├── hooks/               # Custom hooks
│   │   ├── services/            # API client
│   │   └── utils/               # Constants
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Algorithms

### Dijkstra's Algorithm
Used for finding shortest path in the transport network graph.

### Dynamic Edge Weighting
```
weight = base_time + delay + (delay × 0.5) + (capacity² × base_time × 0.3)
```

### Missed Connection Prediction
Based on:
- Buffer time requirements per mode
- Current delays
- Historical patterns (simulated)

## Simulated City Data

The system comes pre-loaded with a fictional city transit network:

**Metro Lines:**
- Blue Line: Airport → Central → Tech Park → University → Business District
- Red Line: Central → Stadium → Market Square → Old City

**Bus Routes:**
- City Circle (101)
- Express (202)
- Cross Town (303)

**Last Mile:**
- North Auto Stand
- South Auto Stand
- West Auto Stand

## License

MIT License
