# Google Photos Utilities

A Python-based toolkit for managing Google Photos with capabilities to download, delete, and organize photos based on dates and albums. All activities are tracked in a MySQL database for audit and monitoring purposes.

## Features

- Download photos by date range
- Download entire albums
- Delete photos by date range
- Delete photos from specific albums
- List all albums with summaries
- Activity tracking in MySQL database (hostname, action, datetime)

## Prerequisites

- Python 3.8 or higher
- MySQL Server 5.7 or higher
- Google Cloud Project with Photos Library API enabled
- OAuth 2.0 credentials for Google Photos API

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd googlephotos-utilities
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up MySQL database

```bash
# Connect to MySQL
mysql -u root -p

# Create database
CREATE DATABASE googlephotos_tracker;

# Import schema
mysql -u root -p googlephotos_tracker < database/schema.sql
```

### 4. Configure Google Photos API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Photos Library API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download the credentials and save as `credentials.json` in the project root

### 5. Configure application

Copy the example configuration file and update with your settings:

```bash
cp config.example.json config.json
```

Edit `config.json` with your MySQL credentials:

```json
{
  "mysql": {
    "host": "localhost",
    "port": 3306,
    "database": "googlephotos_tracker",
    "user": "your_mysql_user",
    "password": "your_mysql_password"
  },
  "download_path": "./downloads"
}
```

## Usage

### Basic Example

```python
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from src.photo_manager import PhotoManager
from src.album_manager import AlbumManager
from src.db_tracker import ActivityTracker
import json

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

# Authenticate with Google Photos
SCOPES = ['https://www.googleapis.com/auth/photoslibrary.readonly']
flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
creds = flow.run_local_server(port=0)

# Initialize activity tracker
tracker = ActivityTracker(
    host=config['mysql']['host'],
    database=config['mysql']['database'],
    user=config['mysql']['user'],
    password=config['mysql']['password'],
    port=config['mysql']['port']
)
tracker.connect()

# Initialize managers
photo_mgr = PhotoManager(creds, tracker)
album_mgr = AlbumManager(creds, tracker)
```

### Download Photos by Date

```python
# Download photos from the last 30 days
end_date = datetime.now()
start_date = end_date - timedelta(days=30)

photos = photo_mgr.download_photos_by_date(
    start_date=start_date,
    end_date=end_date,
    download_path='./downloads/recent'
)

print(f"Downloaded {len(photos)} photos")
```

### List All Albums

```python
albums = album_mgr.list_albums()

for album in albums:
    print(f"Album: {album['title']}")
    print(f"  ID: {album['id']}")
    print(f"  Photos: {album['media_items_count']}")
    print(f"  URL: {album['product_url']}")
    print()
```

### Download Album

```python
# Get album ID from list_albums() or Google Photos URL
album_id = 'YOUR_ALBUM_ID'

photos = album_mgr.download_album(
    album_id=album_id,
    download_path='./downloads/albums'
)

print(f"Downloaded {len(photos)} photos from album")
```

### Get Album Summary

```python
album_id = 'YOUR_ALBUM_ID'
summary = album_mgr.get_album_summary(album_id)

print(f"Album: {summary['title']}")
print(f"Total photos: {summary['media_items_count']}")
print(f"Writable: {summary['is_writable']}")
```

### View Activity Log

```python
# Get recent activities
recent = tracker.get_recent_activities(limit=50)

for activity in recent:
    print(f"{activity['action_datetime']}: {activity['action']} on {activity['hostname']}")
    if activity['details']:
        print(f"  Details: {activity['details']}")

# Get activities by hostname
host_activities = tracker.get_activities_by_hostname('MY-COMPUTER', limit=100)

# Get activities by action type
downloads = tracker.get_activities_by_action('download_album', limit=100)

# Clean up
tracker.disconnect()
```

## Project Structure

```
googlephotos-utilities/
├── src/
│   ├── __init__.py
│   ├── photo_manager.py      # Date-based photo operations
│   ├── album_manager.py       # Album-based operations
│   └── db_tracker.py          # MySQL activity tracking
├── database/
│   └── schema.sql             # MySQL database schema
├── downloads/                 # Default download directory
├── .gitignore
├── requirements.txt
├── config.example.json
├── config.json                # Your configuration (not in git)
├── credentials.json           # Google API credentials (not in git)
└── README.md
```

## Database Schema

The activity log tracks:
- `id`: Auto-increment primary key
- `hostname`: Machine hostname performing the action
- `action`: Type of action (e.g., 'download_album', 'list_albums')
- `details`: Additional information about the action
- `action_datetime`: When the action was performed
- `created_at`: Record creation timestamp

### Views

- `activity_summary`: Aggregated statistics by hostname and action
- `recent_activities`: Activities from the last 24 hours
- `hostname_activity_summary`: Activity counts grouped by hostname

## API Limitations

Note: The Google Photos Library API has certain limitations:
- Direct deletion of media items is not supported through the API
- Download URLs are temporary and expire after a short period
- Rate limits apply based on your Google Cloud project quota

## Security Considerations

- Never commit `credentials.json`, `config.json`, or `token.json` to version control
- Store MySQL credentials securely
- Use environment variables for sensitive configuration in production
- Ensure proper file permissions on configuration files

## Troubleshooting

### Authentication Issues

If you encounter authentication errors:
1. Ensure the Photos Library API is enabled in Google Cloud Console
2. Verify your OAuth 2.0 credentials are for a "Desktop app"
3. Delete any cached `token.json` or `token.pickle` files and re-authenticate

### MySQL Connection Issues

If database connection fails:
1. Verify MySQL is running: `systemctl status mysql` (Linux) or check Services (Windows)
2. Check credentials in `config.json`
3. Ensure the database exists: `SHOW DATABASES;`
4. Verify user permissions: `SHOW GRANTS FOR 'user'@'localhost';`

### Download Issues

If downloads fail:
1. Check your internet connection
2. Verify API quota in Google Cloud Console
3. Ensure the download directory is writable
4. Check the activity log for error details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Google Photos Library API documentation
- Python Google API Client Library
- MySQL Connector/Python
