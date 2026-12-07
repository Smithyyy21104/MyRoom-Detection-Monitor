import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from uploader import EventUploader

class UploaderTests(unittest.TestCase):
    def test_token_is_required(self):
        with self.assertRaises(ValueError):
            EventUploader('https://example.com', '')

    @patch('uploader.requests.post')
    def test_posts_jpeg_with_token_and_suffix(self, mocked_post):
        mocked_post.return_value.json.return_value = {'id': 12}
        frame = np.zeros((48, 64, 3), dtype=np.uint8)
        client = EventUploader('https://example.com/', 'test-token', '1234')
        result = client.send(['person'], frame)
        self.assertEqual(result['id'], 12)
        args, kwargs = mocked_post.call_args
        self.assertEqual(args[0], 'https://example.com/api_root/Post/')
        self.assertEqual(kwargs['headers']['Authorization'], 'Token test-token')
        self.assertIn('person_1234_', kwargs['data']['title'])
        self.assertEqual(kwargs['files']['image'][2], 'image/jpeg')
        self.assertTrue(kwargs['files']['image'][1].startswith(b'\xff\xd8'))
        self.assertEqual(kwargs['timeout'], 20)
        mocked_post.return_value.raise_for_status.assert_called_once()

if __name__ == '__main__':
    unittest.main()
