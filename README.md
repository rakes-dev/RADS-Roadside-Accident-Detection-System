# RADS (Road Accident Detection System)

A Flask-based web application for real-time road accident detection using computer vision and YOLO object detection.

## Features

- **Real-time Accident Detection**: Upload video files for automatic accident detection
- **Multi-rule Detection Algorithm**: Uses 5 independent rules for robust accident detection
- **Operator Dashboard**: Web interface for operators to upload and analyze videos
- **SMS Alerts**: Automatic SMS notifications for detected accidents
- **Database Logging**: Comprehensive logging of detections and alerts
- **User Authentication**: Secure login system for operators

## Installation

### Prerequisites

- Python 3.8+
- MySQL (optional, SQLite fallback available)

### Setup

1. **Clone/Download the project**
   ```bash
   cd /path/to/rads
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Database Setup**
   ```bash
   python database.py  # Creates tables
   ```

5. **Model Setup**
   - Place your trained YOLO model file as `model/best.pt`
   - The model should be trained on vehicle detection

## Configuration

### Environment Variables

- `SECRET_KEY`: Flask secret key (change in production)
- `UPLOAD_FOLDER`: Directory for video uploads
- `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`: MySQL database config
- `FAST2SMS_API_KEY`: API key for SMS alerts
- `ALERT_PHONE_NUMBER`: Phone number for accident alerts

### Database

The application supports both MySQL and SQLite:

- **MySQL**: Set environment variables for MySQL connection
- **SQLite**: Automatic fallback if MySQL is not available

## Usage

### Running the Application

```bash
python app.py
```

Access the application at `http://localhost:5000`

### API Endpoints

- `GET /`: Redirects to login
- `GET/POST /login`: User authentication
- `GET /dashboard`: Main dashboard (requires login)
- `POST /analyze`: Upload and analyze video
- `POST /send_alert`: Send SMS alert
- `GET /logout`: Logout user

### Detection Model

The accident detection uses a multi-rule system:

1. **Velocity Drop**: Sudden deceleration detection
2. **Bounding Box Overlap**: Collision detection via IoU
3. **Area Change**: Sudden size changes (spins/flips)
4. **Abnormal Stop**: Unexpected stopping after high speed
5. **Trajectory Deviation**: Sharp direction changes

## Development

### Project Structure

```
rads/
├── app.py                 # Main Flask application
├── database.py           # Database connection and setup
├── requirements.txt      # Python dependencies
├── .env.example         # Environment configuration template
├── model/
│   ├── detect.py        # Accident detection logic
│   └── best.pt          # YOLO model weights (not included)
├── templates/           # Jinja2 templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
└── uploads/             # Video upload directory
    └── videos/
```

### Adding New Detection Rules

Edit `model/detect.py` in the `AccidentDetector.process_frame()` method.

### Testing

```bash
# Install test dependencies
pip install pytest

# Run tests
pytest
```

## Security Considerations

- Change the default `SECRET_KEY` in production
- Use HTTPS in production
- Validate file uploads properly
- Store API keys securely as environment variables
- Implement rate limiting for API endpoints

## Troubleshooting

### Common Issues

1. **"ultralytics not installed"**
   ```bash
   pip install ultralytics
   ```

2. **"Model not found"**
   - Ensure `model/best.pt` exists
   - Check file permissions

3. **Database connection errors**
   - Verify MySQL credentials in `.env`
   - Check if MySQL service is running

4. **Video processing fails**
   - Ensure OpenCV is properly installed
   - Check video file format compatibility

### Logs

Check application logs for detailed error information. Logs are written to console by default.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.