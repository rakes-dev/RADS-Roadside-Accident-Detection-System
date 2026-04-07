# RADS (Roadside Accident Detection System)

A Flask web application for detecting road accidents from uploaded video using YOLO-based detection and MongoDB logging.

## Features

- Video upload and accident detection
- Operator login, registration, and dashboard
- MongoDB logging for operators, detections, and alerts
- SMS alert notifications via Fast2SMS
- YOLO-based model inference using `model/detect.py`

## Requirements

- Python 3.8+
- MongoDB / MongoDB Atlas
- `model/best.pt` YOLO weights file

## Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd "RADS-Roadside Accident Detection System"
   ```

2. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root with values such as:
   ```env
   MONGODB_URI=<your_mongodb_connection_string>
   SECRET_KEY=<your_secret_key>
   UPLOAD_FOLDER=uploads/videos
   FAST2SMS_API_KEY=<your_fast2sms_api_key>
   ALERT_PHONE_NUMBER=<recipient_phone_number>
   ```

5. Place the YOLO model weights at `model/best.pt`.

## Running the application

```bash
python app.py
```

Then open `http://localhost:5000` in your browser.

## Database

The app uses MongoDB and expects a connection string in `MONGODB_URI`.
The database name is `rads_db`, and indexes are created automatically on startup.

## Project Structure

```
.
├── app.py                  # Main Flask application
├── database.py             # MongoDB connection and initialization
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── CLOUD_MONGODB_SETUP.md   # MongoDB setup notes
├── data/                   # Example JSON logs and operator data
│   ├── alert_logs.json
│   ├── detection_logs.json
│   └── operators.json
├── flask_session/          # Flask session runtime storage (ignored)
├── model/                  # Detection model code and weights
│   ├── detect.py
│   └── best.pt
├── templates/              # Jinja2 templates
│   ├── dashboard.html
│   ├── index.html
│   ├── login.html
│   └── register.html
├── uploads/                # Uploaded video files (ignored)
│   └── videos/
├── test_app.py             # Application tests
└── test_registration.py    # Registration flow tests
```

## Environment variables

- `MONGODB_URI`: MongoDB connection string
- `SECRET_KEY`: Flask secret key
- `UPLOAD_FOLDER`: Upload folder path (default `uploads/videos`)
- `FAST2SMS_API_KEY`: Fast2SMS API key for SMS alerts
- `ALERT_PHONE_NUMBER`: Destination phone number for alerts

## Usage

- `GET /` redirects to login or dashboard
- `GET/POST /login` authenticates operators
- `GET/POST /register` registers new operators
- `GET /dashboard` shows the operator dashboard
- `POST /analyze` uploads and processes a video
- `POST /send_alert` sends an SMS alert and logs it
- `GET /logout` logs out the operator

## Testing

Install pytest if needed:

```bash
pip install pytest
pytest
```

## Notes

- `model/best.pt` is required for detection and is not included in the repository.
- `.gitignore` excludes runtime files such as `venv/`, `uploads/`, `flask_session/`, `.env`, and logs.
- The app uses MongoDB, not MySQL or SQLite.

## Security

- Keep `.env` out of source control
- Use a strong `SECRET_KEY`
- Run behind HTTPS in production
- Validate file uploads and limit file sizes

## Contributing

1. Fork the repository
2. Create a branch
3. Make changes and add tests
4. Open a pull request
