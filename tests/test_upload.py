import unittest
from unittest.mock import MagicMock
import sys
import os

class TestUpload(unittest.TestCase):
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

    def test_upload_to_gcs_success(self):
        mock_bucket = MagicMock()
        mock_blob = MagicMock()
        self.mock_client.bucket.return_value = mock_bucket
        mock_bucket.blob.return_value = mock_blob
        
        result = self.server.upload_to_gcs(b"file content", "test.png", bucket_name="test-bucket")
        
        self.assertTrue(result)
        self.mock_client.bucket.assert_called_with("test-bucket")
        mock_bucket.blob.assert_called_with("test.png")
        mock_blob.upload_from_string.assert_called_with(b"file content")

    def test_upload_to_gcs_failure(self):
        self.mock_storage.Client.side_effect = Exception("Auth failed")
        
        result = self.server.upload_to_gcs(b"file content", "test.png", bucket_name="test-bucket")
        
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
