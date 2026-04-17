# 🚗 BMW Global Analytics Dashboard

A full-stack web application for analyzing BMW global sales data (2010–2024) with an AI-powered car image recognition feature.

---

## 📁 Project Structure

```
bmw-analytics/
├── backend/
│   ├── app.py              # Flask REST API server
│   ├── requirements.txt    # Python dependencies
│   ├── bmw_data.csv        # Full dataset (50,000 records)
│   └── data_summary.json   # Pre-computed summary stats
│
├── frontend/
│   └── index.html          # Single-page frontend app
│
└── README.md
```

---

## ⚙️ Features

| Feature | Description |
|---|---|
| 📊 Dashboard | Interactive charts for sales by region, model, year, fuel type |
| 🔍 Filters | Filter all charts by Model, Region, or Year |
| 🚗 Image Analyzer | Upload a BMW photo → AI identifies model + shows sales data |
| 📄 Report | Per-model detailed report with charts (printable as PDF) |

---

## 🚀 Setup & Run

### 1. Backend (Flask API)

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key (required for Image Analyzer)
export ANTHROPIC_API_KEY=your_api_key_here    # Linux/Mac
set ANTHROPIC_API_KEY=your_api_key_here       # Windows CMD
$env:ANTHROPIC_API_KEY="your_api_key_here"    # PowerShell

# Start the server
python app.py
```

Backend runs at: **http://localhost:5000**

### 2. Frontend

Simply open `frontend/index.html` in your browser.

> **Tip**: For best results, serve with a local server:
> ```bash
> cd frontend
> python3 -m http.server 3000
> ```
> Then open: http://localhost:3000

---

## 🔑 Getting an Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign up / log in
3. Navigate to **API Keys** → **Create Key**
4. Copy and set as `ANTHROPIC_API_KEY` environment variable

> The Image Analyzer feature requires this key. The Dashboard and Report features work without it.

---

## 📊 Dataset Info

- **Source**: BMW Sales Data 2010–2024
- **Records**: 50,000
- **Columns**: Model, Year, Region, Color, Fuel_Type, Transmission, Engine_Size_L, Mileage_KM, Price_USD, Sales_Volume, Sales_Classification
- **Models**: 3 Series, 5 Series, 7 Series, M3, M5, X1, X3, X5, X6, i3, i8
- **Regions**: Asia, Europe, North America, South America, Middle East, Africa

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/summary` | Global stats and pre-computed aggregations |
| GET | `/api/sales/region` | Sales by region (supports `?model=&year=` filters) |
| GET | `/api/sales/model` | Sales by model (supports `?region=&year=` filters) |
| GET | `/api/sales/yearly` | Yearly trend (supports `?model=&region=` filters) |
| GET | `/api/sales/fuel` | Fuel type distribution |
| POST | `/api/analyze-image` | AI image analysis (requires API key) |
| POST | `/api/report` | Generate detailed model report |

---

## 📤 GitHub Upload

```bash
git init
git add .
git commit -m "Initial commit: BMW Analytics Dashboard"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/bmw-analytics.git
git push -u origin main
```

---

## 🛠️ Tech Stack

- **Backend**: Python · Flask · Pandas · Flask-CORS
- **Frontend**: Vanilla JS · Chart.js · HTML5/CSS3
- **AI**: Claude Sonnet (Anthropic API) for image recognition
- **Data**: CSV (50K records)

---

## 📸 How to Use Image Analyzer

1. Start the backend server with your API key set
2. Click **Image Analyzer** tab in the app
3. Upload or drag & drop a BMW photo
4. Click **Analyze Car**
5. AI will identify the model and show:
   - Global sales figures from the dataset
   - Average price worldwide
   - Regional breakdown with bar visualization
   - Key facts about the model

---

Made with ❤️ using Claude AI
