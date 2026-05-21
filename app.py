import os
import requests
from flask import Flask, render_template, request, flash, redirect, url_for

app = Flask(__name__)
# Secret key needed to securely flash messages to the user UI
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_fallback_key_123')

# API Configuration (Loaded via Environment Variables in Production)
WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY', 'YOUR_OPENWEATHER_KEY')
NEWS_API_KEY = os.environ.get('NEWS_API_KEY', 'YOUR_NEWSAPI_KEY')

# Mock storage representing a simplified simulation for "received" emails
MOCK_INBOX = [
    {"id": 1, "sender": "client@example.com", "subject": "Project Requirements", "body": "Please review the attached dashboard brief."},
    {"id": 2, "sender": "test@newsapi.org", "subject": "API Status Update", "body": "Your developer tier quota has been reset for the week."}
]

@app.route('/')
def index():
    # 1. REST Countries API - Load default data for dashboard cards
    country_data = []
    countries = ['usa', 'philippines', 'canada']
    for c in countries:
        try:
            res = requests.get(f'https://restcountries.com/v3.1/name/{c}?fullText=true', timeout=5)
            if res.status_code == 200:
                data = res.json()[0]
                country_data.append({
                    'name': data['name']['common'],
                    'capital': data.get('capital', ['N/A'])[0],
                    'population': f"{data['population']:,}",
                    'flag': data['flags']['png']
                })
        except requests.RequestException:
            pass

    # 2. NewsAPI - Load global tech headlines
    news_articles = []
    try:
        news_url = f'https://newsapi.org/v2/top-headlines?category=technology&language=en&apiKey={NEWS_API_KEY}'
        news_res = requests.get(news_url, timeout=5)
        if news_res.status_code == 200:
            news_articles = news_res.json().get('articles', [])[:3] # Limit to top 3
    except requests.RequestException:
        pass

    return render_template('index.html', countries=country_data, articles=news_articles)

@app.route('/weather', methods=['GET', 'POST'])
def weather():
    weather_data = None
    city = "Manila" # Default search term
    
    if request.method == 'POST':
        city = request.form.get('city', '').strip()
        
    if city:
        try:
            url = f'https://api.openweathermap.org/data/2.5/weather?q={city}&units=metric&appid={WEATHER_API_KEY}'
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                raw = res.json()
                weather_data = {
                    'city': raw['name'],
                    'temp': round(raw['main']['temp']),
                    'desc': raw['weather'][0]['description'].title(),
                    'humidity': raw['main']['humidity']
                }
            else:
                flash(f"City '{city}' not found. Please verify spelling.", "danger")
        except requests.RequestException:
            flash("Unable to connect to the weather provider.", "danger")
            
    return render_template('weather.html', weather=weather_data)

@app.route('/email', methods=['GET', 'POST'])
def email_manager():
    if request.method == 'POST':
        recipient = request.form.get('to')
        subject = request.form.get('subject')
        body = request.form.get('body')
        
        # Real-World production email implementation requires standard library smtplib setup.
        # For immediate test validation, we verify parameters & simulate outbox transfer.
        if recipient and subject and body:
            flash(f"Success! Outbound email dispatched to {recipient}.", "success")
        else:
            flash("All email form fields are required.", "warning")
        return redirect(url_for('email_manager'))
        
    return render_template('email.html', inbox=MOCK_INBOX)

if __name__ == '__main__':
    app.run(debug=True)