import os
import io
import wave
import numpy as np
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from PIL import Image
from django.conf import settings

from SteganoSpeech.services import image_steganography, audio_steganography

class SteganographyServiceTest(TestCase):
    def setUp(self):
        self.media_root = settings.MEDIA_ROOT
        if not os.path.exists(self.media_root):
            os.makedirs(self.media_root)

    def test_image_encode_decode(self):
        # Create a dummy RGB image
        img = Image.new('RGB', (100, 100), color='red')
        img_path = os.path.join(self.media_root, 'test_in.png')
        img.save(img_path)
        
        message = "Hello, World! 🌍 Unicode Test"
        out_path = os.path.join(self.media_root, 'test_out.png')
        
        # Test Encode
        image_steganography.encode_text(img_path, message, out_path)
        self.assertTrue(os.path.exists(out_path))
        
        # Test Decode
        decoded = image_steganography.decode_text(out_path)
        self.assertEqual(decoded, message)
        
        # Cleanup
        os.remove(img_path)
        os.remove(out_path)

    def test_audio_encode_decode(self):
        # Create a dummy 16-bit WAV file
        aud_path = os.path.join(self.media_root, 'test_in.wav')
        params = (1, 2, 44100, 44100, 'NONE', 'not compressed') # mono, 16-bit
        with wave.open(aud_path, 'wb') as fd:
            fd.setparams(params)
            # Create a simple sine wave or just random data
            data = np.random.randint(-32768, 32767, 1000, dtype=np.int16)
            fd.writeframes(data.tobytes())
            
        message = "Secret Audio Message 123"
        out_path = os.path.join(self.media_root, 'test_out.wav')
        
        # Test Encode
        audio_steganography.encode_text(aud_path, message, out_path)
        self.assertTrue(os.path.exists(out_path))
        
        # Test Decode
        decoded = audio_steganography.decode_text(out_path)
        self.assertEqual(decoded, message)
        
        # Cleanup
        os.remove(aud_path)
        os.remove(out_path)

class SteganoAPITest(APITestCase):
    def test_image_api_flow(self):
        # 1. Create dummy image
        img_io = io.BytesIO()
        Image.new('RGB', (50, 50)).save(img_io, format='PNG')
        img_io.seek(0)
        img_file = SimpleUploadedFile("test.png", img_io.read(), content_type="image/png")
        
        # 2. Call Encode API
        url_encode = reverse('encode_image')
        response = self.client.post(url_encode, {'image': img_file, 'message': 'API Test'}, format='multipart')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('encoded_image_url', response.data)
        
        # 3. In a real test we'd download and decode, but here we'll just check success.
        # To test decode API, we'd need to mock the file back.
