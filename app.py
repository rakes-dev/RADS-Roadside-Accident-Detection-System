from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_session import Session
from werkzeug.utils import secure_filename
from database import get_db_connection, init_database
import os
import json
import subprocess
import requests
import bcrypt
import logging
import uuid
import sys
from datetime import datetime
from dotenv import load_dotenv
from bson import ObjectId

# ------------------ INIT ------------------ #

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Config
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads/videos')
app.config['SESSION_TYPE'] = 'filesystem'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB

Session(app)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize DB
try:
    init_database()
    logger.info("Database initialized")
except Exception as e:
    logger.error(f"DB init failed: {e}")

# ------------------ HELPERS ------------------ #

def allowed_file(filename):
    allowed_extensions = {'mp4', 'avi', 'mov', 'mkv', 'webm'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions


def require_login():
    if 'operator_id' not in session:
        return False
    return True


# ------------------ ROUTES ------------------ #

@app.route('/')
def index():
    return redirect(url_for('dashboard') if require_login() else url_for('login'))


# ---------- AUTH ---------- #

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        try:
            db = get_db_connection()
            user = db.operators.find_one({"username": username})

            if user and bcrypt.checkpw(password.encode(), user['password'].encode()):
                session['operator_id'] = str(user['_id'])
                session['username'] = user['username']
                session['location'] = user.get('location')

                return redirect(url_for('dashboard'))

        except Exception as e:
            logger.error(f"Login error: {e}")

        return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            data = request.form

            password = data.get('password')
            confirm_password = data.get('confirm_password')

            if password != confirm_password:
                flash("Passwords do not match", "error")
                return redirect(url_for('register'))

            if len(password) < 6:
                flash("Password must be at least 6 characters", "error")
                return redirect(url_for('register'))

            db = get_db_connection()

            if db.operators.find_one({"username": data.get('username')}):
                flash("Username already exists", "error")
                return redirect(url_for('register'))

            hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

            operator = {
                "username": data.get('username'),
                "password": hashed_password,
                "first_name": data.get('first_name'),
                "last_name": data.get('last_name'),
                "email": data.get('email'),
                "phone": data.get('phone'),
                "location": data.get('location'),
                "created_at": datetime.utcnow()
            }

            db.operators.insert_one(operator)

            flash("Registration successful!", "success")
            return redirect(url_for('login'))

        except Exception as e:
            logger.error(f"Registration error: {e}")
            flash("Registration failed", "error")
            return redirect(url_for('register'))

    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# ---------- DASHBOARD ---------- #

@app.route('/dashboard')
def dashboard():
    if not require_login():
        return redirect(url_for('login'))

    return render_template('dashboard.html')


# ---------- ANALYSIS ---------- #

@app.route('/analyze', methods=['POST'])
def analyze():
    if not require_login():
        return jsonify({'error': 'Unauthorized'}), 401

    if 'video' not in request.files:
        return jsonify({'error': 'No video uploaded'}), 400

    file = request.files['video']

    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file'}), 400

    filename = f"{uuid.uuid4()}_{secure_filename(file.filename)}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    data = {"accident": False, "confidence": 0.0}

    try:
        file.save(filepath)

        result = subprocess.check_output(
            [sys.executable, 'model/detect.py', filepath],
            stderr=subprocess.STDOUT,
            timeout=300
        )

        data = json.loads(result.decode())

    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Detection timeout', **data}), 500

    except Exception as e:
        logger.error(f"Detection error: {e}")
        return jsonify({'error': str(e), **data}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

    # Log result
    try:
        db = get_db_connection()
        db.detection_logs.insert_one({
            "operator_id": ObjectId(session['operator_id']),
            "filename": filename,
            "accident_detected": data['accident'],
            "confidence": data['confidence'],
            "detected_at": datetime.utcnow()
        })
    except Exception as e:
        logger.error(f"Logging failed: {e}")

    return jsonify({
    "accident": data["accident"],
    "confidence": data["confidence"],
    "video": data["output_video"]
})


# ---------- ALERT ---------- #

@app.route('/send_alert', methods=['POST'])
def send_alert():
    if not require_login():
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json()

    if not data or 'location' not in data or 'confidence' not in data:
        return jsonify({'error': 'Missing fields'}), 400

    api_key = os.getenv('FAST2SMS_API_KEY')
    phone = os.getenv('ALERT_PHONE_NUMBER')

    if not api_key or not phone:
        return jsonify({'error': 'SMS not configured'}), 500

    message = f"🚨 ACCIDENT ALERT! Location: {data['location']} | Confidence: {data['confidence']}%"

    sms_sent = False

    try:
        response = requests.post(
            "https://www.fast2sms.com/dev/bulkV2",
            json={"route": "q", "message": message, "numbers": phone},
            headers={"authorization": api_key},
            timeout=10
        )
        sms_sent = response.status_code == 200

    except Exception as e:
        logger.error(f"SMS error: {e}")

    # Log alert
    try:
        db = get_db_connection()
        db.alert_logs.insert_one({
            "operator_id": ObjectId(session['operator_id']),
            "location": data['location'],
            "confidence": data['confidence'] / 100,
            "sms_sent": sms_sent,
            "sent_at": datetime.utcnow()
        })
    except Exception as e:
        logger.error(f"Alert log failed: {e}")

    return jsonify({'success': True, 'sms_sent': sms_sent})

# ------------------ RUN ------------------ #

if __name__ == '__main__':
    app.run(debug=True)