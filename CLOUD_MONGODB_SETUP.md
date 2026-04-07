# RADS - Road Accident Detection System

## Setup Instructions

### Database Configuration

This application supports both local and cloud MongoDB connections.

#### Option 1: Cloud MongoDB (Recommended)

1. Create a MongoDB Atlas account at https://www.mongodb.com/atlas
2. Create a new cluster
3. Go to Database > Connect > Connect your application
4. Copy the connection string
5. Update your `.env` file:

```env
MONGODB_URI=mongodb+srv://your-username:your-password@cluster0.xxxxx.mongodb.net/rads_db?retryWrites=true&w=majority
```

#### Option 2: Local MongoDB

If you prefer local MongoDB:

1. Install MongoDB locally
2. Update your `.env` file with local settings:

```env
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_DATABASE=rads_db
MONGODB_USERNAME=your-username
MONGODB_PASSWORD=your-password
```

#### Option 3: File-based Storage (Development)

If MongoDB is not available, the application automatically falls back to JSON file storage in the `data/` directory.

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python -m flask run
```

3. Open http://127.0.0.1:5000 in your browser

## Features

- User registration and authentication
- Video upload and accident detection
- Real-time monitoring dashboard
- Emergency alert system
- Detection logging

## Database Collections

- `operators`: User accounts
- `detection_logs`: Video analysis results
- `alert_logs`: Emergency alerts sent