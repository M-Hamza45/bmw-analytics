from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import json
import os
import base64
import requests

app = Flask(__name__)
CORS(app)

# Load data
DATA_PATH = os.path.join(os.path.dirname(__file__), 'bmw_data.csv')
SUMMARY_PATH = os.path.join(os.path.dirname(__file__), 'data_summary.json')

df = pd.read_csv(DATA_PATH)

with open(SUMMARY_PATH) as f:
    summary = json.load(f)


@app.route('/api/summary', methods=['GET'])
def get_summary():
    """Return global summary stats"""
    return jsonify(summary)


@app.route('/api/sales/region', methods=['GET'])
def sales_by_region():
    model = request.args.get('model')
    year = request.args.get('year')
    filtered = df.copy()
    if model:
        filtered = filtered[filtered['Model'] == model]
    if year:
        filtered = filtered[filtered['Year'] == int(year)]
    result = filtered.groupby('Region').agg(
        total_sales=('Sales_Volume', 'sum'),
        avg_price=('Price_USD', 'mean'),
        count=('Model', 'count')
    ).reset_index()
    result['avg_price'] = result['avg_price'].round(2)
    return jsonify(result.to_dict(orient='records'))


@app.route('/api/sales/model', methods=['GET'])
def sales_by_model():
    region = request.args.get('region')
    year = request.args.get('year')
    filtered = df.copy()
    if region:
        filtered = filtered[filtered['Region'] == region]
    if year:
        filtered = filtered[filtered['Year'] == int(year)]
    result = filtered.groupby('Model').agg(
        total_sales=('Sales_Volume', 'sum'),
        avg_price=('Price_USD', 'mean'),
        count=('Model', 'count')
    ).reset_index()
    result['avg_price'] = result['avg_price'].round(2)
    return jsonify(result.to_dict(orient='records'))


@app.route('/api/sales/yearly', methods=['GET'])
def sales_yearly():
    model = request.args.get('model')
    region = request.args.get('region')
    filtered = df.copy()
    if model:
        filtered = filtered[filtered['Model'] == model]
    if region:
        filtered = filtered[filtered['Region'] == region]
    result = filtered.groupby('Year').agg(
        total_sales=('Sales_Volume', 'sum'),
        avg_price=('Price_USD', 'mean')
    ).reset_index()
    result['avg_price'] = result['avg_price'].round(2)
    return jsonify(result.to_dict(orient='records'))


@app.route('/api/sales/fuel', methods=['GET'])
def sales_by_fuel():
    result = df.groupby('Fuel_Type').agg(
        total_sales=('Sales_Volume', 'sum'),
        avg_price=('Price_USD', 'mean')
    ).reset_index()
    result['avg_price'] = result['avg_price'].round(2)
    return jsonify(result.to_dict(orient='records'))


@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """Analyze BMW car image using Claude API and return sales + price data"""
    data = request.get_json()
    image_data = data.get('image')  # base64 encoded
    image_type = data.get('type', 'image/jpeg')

    if not image_data:
        return jsonify({'error': 'No image provided'}), 400

    ANTHROPIC_API_KEY = os.environ.get('ANTHROPIC_API_KEY', '')

    headers = {
        'Content-Type': 'application/json',
        'x-api-key': ANTHROPIC_API_KEY,
        'anthropic-version': '2023-06-01'
    }

    # Build context from data
    model_sales_context = json.dumps(summary['model_sales'], indent=2)
    region_sales_context = json.dumps(summary['region_sales'], indent=2)

    prompt = f"""You are a BMW car expert and data analyst. Analyze this car image and identify the BMW model.

Available BMW models in our dataset: {', '.join(summary['models'])}

Our sales data by model:
{model_sales_context}

Our sales data by region:
{region_sales_context}

Instructions:
1. Identify which BMW model this is from the available list
2. Provide detailed analysis

Respond ONLY in this exact JSON format (no markdown, no extra text):
{{
  "identified_model": "model name from our list",
  "confidence": "High/Medium/Low",
  "description": "Brief description of the car",
  "global_sales": {{
    "total_units": 12345,
    "top_region": "region name",
    "data_years": "2010-2024"
  }},
  "price_info": {{
    "avg_price_usd": 75000,
    "price_range": "$X - $Y",
    "market_segment": "Luxury/Ultra-Luxury/Sports"
  }},
  "regional_breakdown": [
    {{"region": "Asia", "sales": 5000, "avg_price": 75000}},
    {{"region": "Europe", "sales": 4000, "avg_price": 80000}},
    {{"region": "North America", "sales": 3000, "avg_price": 78000}},
    {{"region": "Middle East", "sales": 2000, "avg_price": 85000}},
    {{"region": "South America", "sales": 1000, "avg_price": 70000}},
    {{"region": "Africa", "sales": 500, "avg_price": 65000}}
  ],
  "key_facts": ["fact1", "fact2", "fact3"]
}}"""

    payload = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 1500,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": image_type,
                            "data": image_data
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }
        ]
    }

    try:
        response = requests.post(
            'https://api.anthropic.com/v1/messages',
            headers=headers,
            json=payload,
            timeout=30
        )
        result = response.json()

        if 'content' in result and len(result['content']) > 0:
            text = result['content'][0]['text']
            # Clean up JSON
            text = text.strip()
            if text.startswith('```'):
                text = text.split('```')[1]
                if text.startswith('json'):
                    text = text[4:]
            parsed = json.loads(text)

            # Enrich with real dataset data
            identified = parsed.get('identified_model', '')
            model_row = next((m for m in summary['model_sales'] if m['Model'] == identified), None)
            if model_row:
                parsed['real_data'] = {
                    'total_sales_in_dataset': model_row['total_sales'],
                    'avg_price_in_dataset': round(model_row['avg_price'], 2),
                    'total_records': model_row['count']
                }

            return jsonify({'success': True, 'analysis': parsed})
        else:
            return jsonify({'error': 'AI analysis failed', 'details': result}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/report', methods=['POST'])
def generate_report():
    """Generate a detailed report for a specific model"""
    data = request.get_json()
    model = data.get('model')

    if not model:
        return jsonify({'error': 'Model required'}), 400

    filtered = df[df['Model'] == model]

    if filtered.empty:
        return jsonify({'error': 'Model not found'}), 404

    # Regional breakdown
    regional = filtered.groupby('Region').agg(
        total_sales=('Sales_Volume', 'sum'),
        avg_price=('Price_USD', 'mean'),
        count=('Model', 'count')
    ).reset_index()
    regional['avg_price'] = regional['avg_price'].round(2)

    # Yearly trend
    yearly = filtered.groupby('Year').agg(
        total_sales=('Sales_Volume', 'sum'),
        avg_price=('Price_USD', 'mean')
    ).reset_index()
    yearly['avg_price'] = yearly['avg_price'].round(2)

    # Fuel breakdown
    fuel = filtered.groupby('Fuel_Type').agg(
        total_sales=('Sales_Volume', 'sum')
    ).reset_index()

    # Color breakdown
    color = filtered.groupby('Color').agg(
        total_sales=('Sales_Volume', 'sum')
    ).reset_index().nlargest(5, 'total_sales')

    report = {
        'model': model,
        'summary': {
            'total_sales': int(filtered['Sales_Volume'].sum()),
            'total_records': len(filtered),
            'avg_price': round(float(filtered['Price_USD'].mean()), 2),
            'min_price': int(filtered['Price_USD'].min()),
            'max_price': int(filtered['Price_USD'].max()),
            'top_region': regional.nlargest(1, 'total_sales')['Region'].values[0],
            'best_year': yearly.nlargest(1, 'total_sales')['Year'].values[0]
        },
        'regional_breakdown': regional.to_dict(orient='records'),
        'yearly_trend': yearly.to_dict(orient='records'),
        'fuel_breakdown': fuel.to_dict(orient='records'),
        'popular_colors': color.to_dict(orient='records')
    }

    return jsonify(report)


@app.route('/api/models', methods=['GET'])
def get_models():
    return jsonify(summary['models'])


@app.route('/api/regions', methods=['GET'])
def get_regions():
    return jsonify(summary['regions'])


if __name__ == '__main__':
    app.run(debug=True, port=5000)
