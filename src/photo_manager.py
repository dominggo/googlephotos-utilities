"""
Photo Manager Module
Handles downloading and deleting photos based on dates
"""

import os
from datetime import datetime, timedelta
from typing import List, Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
import io
from .db_tracker import ActivityTracker


class PhotoManager:
    def __init__(self, credentials: Credentials, db_tracker: Optional[ActivityTracker] = None):
        """
        Initialize Photo Manager with Google API credentials

        Args:
            credentials: Google OAuth2 credentials
            db_tracker: Optional activity tracker for logging actions
        """
        self.service = build('photoslibrary', 'v1', credentials=credentials, static_discovery=False)
        self.db_tracker = db_tracker

    def download_photos_by_date(self, start_date: datetime, end_date: datetime,
                                download_path: str = './downloads') -> List[dict]:
        """
        Download photos within a date range

        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            download_path: Directory to save downloaded photos

        Returns:
            List of downloaded photo metadata
        """
        os.makedirs(download_path, exist_ok=True)
        downloaded_photos = []

        # Create filter for date range
        filters = {
            'dateFilter': {
                'ranges': [{
                    'startDate': {
                        'year': start_date.year,
                        'month': start_date.month,
                        'day': start_date.day
                    },
                    'endDate': {
                        'year': end_date.year,
                        'month': end_date.month,
                        'day': end_date.day
                    }
                }]
            }
        }

        try:
            # Search for media items
            results = self.service.mediaItems().search(body={'filters': filters}).execute()
            items = results.get('mediaItems', [])

            for item in items:
                photo_id = item['id']
                filename = item.get('filename', f'{photo_id}.jpg')
                base_url = item['baseUrl']

                # Download the photo
                download_url = f"{base_url}=d"
                filepath = os.path.join(download_path, filename)

                # Use requests or implement download logic
                self._download_file(download_url, filepath)

                downloaded_photos.append({
                    'id': photo_id,
                    'filename': filename,
                    'path': filepath,
                    'creation_time': item.get('mediaMetadata', {}).get('creationTime')
                })

            # Log activity
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='download_by_date',
                    details=f'Downloaded {len(downloaded_photos)} photos from {start_date} to {end_date}'
                )

        except Exception as e:
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='download_by_date_error',
                    details=f'Error: {str(e)}'
                )
            raise

        return downloaded_photos

    def delete_photos_by_date(self, start_date: datetime, end_date: datetime) -> int:
        """
        Delete photos within a date range

        Args:
            start_date: Start date for filtering
            end_date: End date for filtering

        Returns:
            Number of photos deleted
        """
        filters = {
            'dateFilter': {
                'ranges': [{
                    'startDate': {
                        'year': start_date.year,
                        'month': start_date.month,
                        'day': start_date.day
                    },
                    'endDate': {
                        'year': end_date.year,
                        'month': end_date.month,
                        'day': end_date.day
                    }
                }]
            }
        }

        deleted_count = 0

        try:
            results = self.service.mediaItems().search(body={'filters': filters}).execute()
            items = results.get('mediaItems', [])

            for item in items:
                # Note: Google Photos API doesn't support direct deletion
                # This would require using batchRemove from albums or other methods
                # Placeholder for deletion logic
                pass

            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='delete_by_date',
                    details=f'Attempted to delete {len(items)} photos from {start_date} to {end_date}'
                )

        except Exception as e:
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='delete_by_date_error',
                    details=f'Error: {str(e)}'
                )
            raise

        return deleted_count

    def _download_file(self, url: str, filepath: str):
        """
        Download file from URL to filepath

        Args:
            url: URL to download from
            filepath: Local path to save file
        """
        import requests
        response = requests.get(url, stream=True)
        response.raise_for_status()

        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
