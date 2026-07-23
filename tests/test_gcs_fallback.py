import unittest
from unittest.mock import MagicMock
import sys
import os

class TestGCSFallback(unittest.TestCase):
    def setUp(self):
        # Save old modules
        self.old_modules = sys.modules.copy()
        
        # Mock google.cloud.storage
        self.mock_storage = MagicMock()
        self.mock_client = MagicMock()
        self.mock_storage.Client.return_value = self.mock_client
        
        # Link them properly
        mock_google_cloud = MagicMock()
        mock_google_cloud.storage = self.mock_storage
        
        sys.modules['google'] = MagicMock()
        sys.modules['google.cloud'] = mock_google_cloud
        sys.modules['google.cloud.storage'] = self.mock_storage
        
        # Add parent directory to path to import server
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if parent_dir not in sys.path:
            sys.path.append(parent_dir)
        
        # Force reload of server to use mocks
        if 'server' in sys.modules:
            del sys.modules['server']
        import server
        self.server = server

    def tearDown(self):
        # Restore sys.modules
        sys.modules.clear()
        sys.modules.update(self.old_modules)

    def test_fetch_from_gcs_success(self):
        mock_bucket = MagicMock()
        mock_blob = MagicMock()
        self.mock_client.bucket.return_value = mock_bucket
        mock_bucket.blob.return_value = mock_blob
        mock_blob.exists.return_value = True
        mock_blob.download_as_bytes.return_value = b"image data"
        
        result = self.server.fetch_from_gcs("test.jpg", bucket_name="gecx_chat_background")
        
        self.assertEqual(result, b"image data")
        self.mock_client.bucket.assert_called_with("gecx_chat_background")
        mock_bucket.blob.assert_called_with("test.jpg")

    def test_fetch_from_gcs_not_found(self):
        mock_bucket = MagicMock()
        mock_blob = MagicMock()
        self.mock_client.bucket.return_value = mock_bucket
        mock_bucket.blob.return_value = mock_blob
        mock_blob.exists.return_value = False
        
        result = self.server.fetch_from_gcs("test.jpg", bucket_name="gecx_chat_background")
        
        self.assertIsNone(result)

if __name__ == '__main__':
    unittest.main()
