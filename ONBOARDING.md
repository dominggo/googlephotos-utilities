# Onboarding Guide - Google Photos Utilities

This guide will help you get started with the Google Photos Utilities project quickly.

## Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] MySQL Server installed and running
- [ ] Google Cloud Project created
- [ ] Environment configured
- [ ] Dependencies installed
- [ ] Database initialized
- [ ] Test authentication

## Step-by-Step Setup

### 1. Prerequisites Installation

#### Python
```bash
# Check Python version (should be 3.8+)
python --version

# If not installed, download from https://www.python.org/
```

#### MySQL
```bash
# Windows: Download MySQL Installer from https://dev.mysql.com/downloads/installer/
# Linux: sudo apt-get install mysql-server
# macOS: brew install mysql

# Verify installation
mysql --version
```

### 2. Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project:
   - Click "Select a project" → "New Project"
   - Name it "Google Photos Utilities"
   - Click "Create"

3. Enable Photos Library API:
   - Go to "APIs & Services" → "Library"
   - Search for "Photos Library API"
   - Click "Enable"

4. Create OAuth 2.0 Credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - If prompted, configure the OAuth consent screen:
     - User Type: External
     - App name: "Google Photos Utilities"
     - User support email: your email
     - Developer contact: your email
     - Add scope: `https://www.googleapis.com/auth/photoslibrary.readonly`
     - Add test users: your email
   - Application type: "Desktop app"
   - Name: "Google Photos Utilities Desktop"
   - Click "Create"
   - Download JSON and save as `credentials.json` in project root

### 3. Project Setup

```bash
# Navigate to project directory
cd googlephotos-utilities

# Install Python dependencies
pip install -r requirements.txt

# Or use virtual environment (recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Database Setup

```bash
# Start MySQL service
# Windows: net start MySQL80
# Linux: sudo systemctl start mysql
# macOS: brew services start mysql

# Connect to MySQL
mysql -u root -p

# Run the following SQL commands:
```

```sql
-- Create database
CREATE DATABASE googlephotos_tracker;

-- Create user (optional but recommended)
CREATE USER 'gphotos_user'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON googlephotos_tracker.* TO 'gphotos_user'@'localhost';
FLUSH PRIVILEGES;

-- Exit MySQL
EXIT;
```

```bash
# Import schema
mysql -u root -p googlephotos_tracker < database/schema.sql

# Verify tables were created
mysql -u root -p googlephotos_tracker -e "SHOW TABLES;"
```

### 5. Configuration

```bash
# Copy example configuration
cp config.example.json config.json

# Edit config.json with your settings
# Windows: notepad config.json
# Linux/macOS: nano config.json
```

Update the following in `config.json`:
```json
{
  "mysql": {
    "host": "localhost",
    "port": 3306,
    "database": "googlephotos_tracker",
    "user": "gphotos_user",
    "password": "your_secure_password"
  },
  "download_path": "./downloads"
}
```

### 6. First Run Test

Create a test script `test_setup.py`:

```python
from src.db_tracker import ActivityTracker
import json

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

# Test database connection
print("Testing database connection...")
tracker = ActivityTracker(
    host=config['mysql']['host'],
    database=config['mysql']['database'],
    user=config['mysql']['user'],
    password=config['mysql']['password'],
    port=config['mysql']['port']
)

try:
    tracker.connect()
    tracker.log_activity('test_connection', 'Setup verification test')
    print("✓ Database connection successful!")

    # Verify log was created
    activities = tracker.get_recent_activities(limit=1)
    if activities:
        print(f"✓ Activity logged: {activities[0]['action']}")

    tracker.disconnect()
    print("✓ All tests passed!")
except Exception as e:
    print(f"✗ Error: {e}")
```

Run the test:
```bash
python test_setup.py
```

### 7. First Authentication

Create `authenticate.py`:

```python
from google_auth_oauthlib.flow import InstalledAppFlow
import json

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

SCOPES = config['google_api']['scopes']

print("Starting authentication flow...")
flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
creds = flow.run_local_server(port=0)

print("✓ Authentication successful!")
print("You can now use the Google Photos utilities.")
```

Run authentication:
```bash
python authenticate.py
```

This will open your browser to authenticate with Google. After approval, you're ready to use the utilities!

### 8. Quick Usage Examples

#### List Albums
```python
from google_auth_oauthlib.flow import InstalledAppFlow
from src.album_manager import AlbumManager
from src.db_tracker import ActivityTracker
import json

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

# Authenticate
SCOPES = ['https://www.googleapis.com/auth/photoslibrary.readonly']
flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
creds = flow.run_local_server(port=0)

# Initialize
tracker = ActivityTracker(**config['mysql'])
tracker.connect()
album_mgr = AlbumManager(creds, tracker)

# List albums
albums = album_mgr.list_albums()
for album in albums:
    print(f"{album['title']} - {album['media_items_count']} photos")

tracker.disconnect()
```

#### Download Photos by Date
```python
from datetime import datetime, timedelta
from src.photo_manager import PhotoManager

# ... (same authentication setup as above)

photo_mgr = PhotoManager(creds, tracker)

# Download last 7 days
end_date = datetime.now()
start_date = end_date - timedelta(days=7)

photos = photo_mgr.download_photos_by_date(
    start_date=start_date,
    end_date=end_date,
    download_path='./downloads/last_week'
)

print(f"Downloaded {len(photos)} photos")
tracker.disconnect()
```

## Common Issues & Solutions

### Issue: "Module not found" errors
```bash
# Make sure you're in the project root directory
# and virtual environment is activated
pip install -r requirements.txt
```

### Issue: MySQL connection refused
```bash
# Check if MySQL is running
# Windows: net start MySQL80
# Linux: sudo systemctl status mysql
# macOS: brew services list
```

### Issue: Google API authentication fails
- Verify `credentials.json` is in the project root
- Ensure Photos Library API is enabled in Google Cloud Console
- Check that your email is added as a test user in OAuth consent screen

### Issue: Permission denied when creating directories
```bash
# Ensure download directory is writable
mkdir -p downloads
chmod 755 downloads  # Linux/macOS
```

## Project Structure Overview

```
googlephotos-utilities/
├── src/                        # Main source code
│   ├── photo_manager.py        # Date-based operations
│   ├── album_manager.py        # Album operations
│   └── db_tracker.py           # Activity tracking
├── database/                   # Database files
│   └── schema.sql              # MySQL schema
├── downloads/                  # Downloaded photos (created automatically)
├── config.json                 # Your configuration (DO NOT COMMIT)
├── credentials.json            # Google API credentials (DO NOT COMMIT)
├── requirements.txt            # Python dependencies
├── README.md                   # Full documentation
└── ONBOARDING.md              # This file
```

## Next Steps

1. Read through [README.md](README.md) for detailed API documentation
2. Explore the example scripts in the README
3. Create your own scripts for specific workflows
4. Set up scheduled tasks (cron/Task Scheduler) for automated backups

## Getting Help

- Check [README.md](README.md) for detailed usage examples
- Review the troubleshooting section in README.md
- Check Google Photos Library API documentation: https://developers.google.com/photos/library/guides/overview
- Open an issue in the repository if you encounter bugs

## Security Reminders

- Never commit `credentials.json` or `config.json`
- Keep your MySQL password secure
- Regularly rotate your Google API credentials
- Use environment variables for sensitive data in production

Happy organizing your Google Photos!
