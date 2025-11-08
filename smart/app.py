# ------------------------------------------------------------
# SMART FARM APP - SECURE VERSION WITH .ENV SUPPORT
# ------------------------------------------------------------

from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import requests
import os

# --- Load environment variables from .env ---
load_dotenv()

# --- Folder Path Setup (important for correct file loading) ---
current_dir = os.path.abspath(os.path.dirname(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(current_dir, 'templates'),
    static_folder=os.path.join(current_dir, 'static')
)

# --- App Configuration ---
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret_key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smartfarm.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Weather API Configuration (from .env) ---
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
WEATHER_BASE_URL = "https://api.weatherapi.com/v1/current.json"


# ------------------------------------------------------------
# DATABASE MODEL
# ------------------------------------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))

    def set_password(self, password):
        """Password ko hash karke save karta hai."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Password ko verify karta hai."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


# ------------------------------------------------------------
# AUTHENTICATION ROUTES
# ------------------------------------------------------------
@app.before_request
def require_login():
    """Protect pages from unauthorized access."""
    allowed_routes = ['login', 'signup', 'static']
    if request.endpoint not in allowed_routes and 'logged_in' not in session:
        return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    success_message = request.args.get('success_message')
    error = None

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['logged_in'] = True
            session['username'] = user.username
            session['user_id'] = user.id
            return redirect(url_for('index'))
        else:
            error = 'Invalid Username or Password.'

    return render_template('login.html', error=error, success_message=success_message)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        new_username = request.form.get('username')
        new_password = request.form.get('password')

        if User.query.filter_by(username=new_username).first():
            error = 'Username already exists.'
            return render_template('signup.html', error=error)

        if User.query.filter_by(email=email).first():
            error = 'Email already registered.'
            return render_template('signup.html', error=error)

        new_user = User(username=new_username, email=email)
        new_user.set_password(new_password)

        try:
            db.session.add(new_user)
            db.session.commit()
            message = 'Registration successful! Please log in.'
            return redirect(url_for('login', success_message=message))
        except Exception as e:
            db.session.rollback()
            error = 'Error during registration. Try again.'
            return render_template('signup.html', error=error)

    return render_template('signup.html', error=error)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ------------------------------------------------------------
# MAIN PAGES (Protected)
# ------------------------------------------------------------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/weather')
def weather():
    return render_template('weather.html')


@app.route('/schemes')
def schemes():
    return render_template('schemes.html')


@app.route('/market')
def market():
    return render_template('market.html')


@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        name = request.form.get('name')
        message = request.form.get('message')
        print(f"New Feedback from {name}: {message[:40]}...")
        return render_template('feedback.html', message='Thank you for your feedback!')
    return render_template('feedback.html')


# ------------------------------------------------------------
# WEATHER API ENDPOINT (with .env security)
# ------------------------------------------------------------
@app.route('/api/get_weather', methods=['GET'])
def get_weather_data():
    """Fetch weather data securely using WeatherAPI.com"""
    city = request.args.get('city', 'Mumbai')

    if not WEATHER_API_KEY:
        return jsonify({'success': False, 'message': 'Weather API key not found.'}), 500

    params = {
        'key': WEATHER_API_KEY,
        'q': city,
        'aqi': 'no'
    }

    try:
        response = requests.get(WEATHER_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        weather_info = {
            'city': data['location']['name'],
            'temp': data['current']['temp_c'],
            'description': data['current']['condition']['text'],
            'humidity': data['current']['humidity'],
            'wind_speed': data['current']['wind_kph']
        }

        return jsonify({'success': True, 'weather': weather_info})

    except requests.exceptions.RequestException as e:
        print("Weather API Error:", e)
        return jsonify({'success': False, 'message': 'Failed to fetch weather data.'}), 500


# ------------------------------------------------------------
# INITIALIZATION
# ------------------------------------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    print("✅ Smart Farm App running with secure API key loading...")
    app.run(debug=True)
