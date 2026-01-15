"""
Album Manager Module
Handles downloading and deleting photos based on albums, and listing albums
"""

import os
from typing import List, Optional, Dict
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from .db_tracker import ActivityTracker


class AlbumManager:
    def __init__(self, credentials: Credentials, db_tracker: Optional[ActivityTracker] = None):
        """
        Initialize Album Manager with Google API credentials

        Args:
            credentials: Google OAuth2 credentials
            db_tracker: Optional activity tracker for logging actions
        """
        self.service = build('photoslibrary', 'v1', credentials=credentials, static_discovery=False)
        self.db_tracker = db_tracker

    def list_albums(self) -> List[Dict]:
        """
        List all albums with their summaries

        Returns:
            List of albums with metadata
        """
        albums = []
        page_token = None

        try:
            while True:
                results = self.service.albums().list(
                    pageSize=50,
                    pageToken=page_token
                ).execute()

                for album in results.get('albums', []):
                    albums.append({
                        'id': album['id'],
                        'title': album.get('title', 'Untitled'),
                        'product_url': album.get('productUrl', ''),
                        'media_items_count': album.get('mediaItemsCount', 0),
                        'cover_photo_url': album.get('coverPhotoBaseUrl', '')
                    })

                page_token = results.get('nextPageToken')
                if not page_token:
                    break

            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='list_albums',
                    details=f'Listed {len(albums)} albums'
                )

        except Exception as e:
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='list_albums_error',
                    details=f'Error: {str(e)}'
                )
            raise

        return albums

    def get_album_summary(self, album_id: str) -> Dict:
        """
        Get detailed summary of a specific album

        Args:
            album_id: ID of the album

        Returns:
            Album summary with detailed information
        """
        try:
            album = self.service.albums().get(albumId=album_id).execute()

            summary = {
                'id': album['id'],
                'title': album.get('title', 'Untitled'),
                'product_url': album.get('productUrl', ''),
                'media_items_count': album.get('mediaItemsCount', 0),
                'cover_photo_url': album.get('coverPhotoBaseUrl', ''),
                'is_writable': album.get('isWriteable', False)
            }

            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='get_album_summary',
                    details=f'Retrieved summary for album: {album.get("title")}'
                )

            return summary

        except Exception as e:
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='get_album_summary_error',
                    details=f'Error: {str(e)}'
                )
            raise

    def download_album(self, album_id: str, download_path: str = './downloads') -> List[Dict]:
        """
        Download all photos from a specific album

        Args:
            album_id: ID of the album to download
            download_path: Directory to save downloaded photos

        Returns:
            List of downloaded photo metadata
        """
        os.makedirs(download_path, exist_ok=True)
        downloaded_photos = []
        page_token = None

        try:
            # Get album details
            album = self.service.albums().get(albumId=album_id).execute()
            album_title = album.get('title', 'Untitled')

            # Create album subdirectory
            album_path = os.path.join(download_path, self._sanitize_filename(album_title))
            os.makedirs(album_path, exist_ok=True)

            # Search for media items in album
            while True:
                results = self.service.mediaItems().search(
                    body={
                        'albumId': album_id,
                        'pageSize': 100,
                        'pageToken': page_token
                    }
                ).execute()

                items = results.get('mediaItems', [])

                for item in items:
                    photo_id = item['id']
                    filename = item.get('filename', f'{photo_id}.jpg')
                    base_url = item['baseUrl']

                    # Download the photo
                    download_url = f"{base_url}=d"
                    filepath = os.path.join(album_path, filename)

                    self._download_file(download_url, filepath)

                    downloaded_photos.append({
                        'id': photo_id,
                        'filename': filename,
                        'path': filepath,
                        'creation_time': item.get('mediaMetadata', {}).get('creationTime')
                    })

                page_token = results.get('nextPageToken')
                if not page_token:
                    break

            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='download_album',
                    details=f'Downloaded {len(downloaded_photos)} photos from album: {album_title}'
                )

        except Exception as e:
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='download_album_error',
                    details=f'Error: {str(e)}'
                )
            raise

        return downloaded_photos

    def delete_album_photos(self, album_id: str) -> int:
        """
        Delete all photos from a specific album

        Args:
            album_id: ID of the album

        Returns:
            Number of photos deleted
        """
        deleted_count = 0

        try:
            album = self.service.albums().get(albumId=album_id).execute()
            album_title = album.get('title', 'Untitled')

            # Note: Google Photos API doesn't support direct deletion of media items
            # This would require using batchRemove or other methods
            # Placeholder for deletion logic

            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='delete_album_photos',
                    details=f'Attempted to delete photos from album: {album_title}'
                )

        except Exception as e:
            if self.db_tracker:
                self.db_tracker.log_activity(
                    action='delete_album_photos_error',
                    details=f'Error: {str(e)}'
                )
            raise

        return deleted_count

    def _sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename to remove invalid characters

        Args:
            filename: Original filename

        Returns:
            Sanitized filename
        """
        import re
        return re.sub(r'[<>:"/\\|?*]', '_', filename)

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
