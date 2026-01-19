from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import os
import uuid

# Import services & utils
from .services import image_steganography
from .services import audio_steganography
from .services import tts_service
from .utils import save_temp_file

class ImageEncodeView(APIView):
    def post(self, request, *args, **kwargs):
        image_file = request.FILES.get('image')
        message = request.data.get('message')

        if not image_file or not message:
            return Response({"error": "Both 'image' and 'message' are required."}, status=status.HTTP_400_BAD_REQUEST)

        if not image_file.content_type.startswith('image/'):
            return Response({"error": "Invalid file type. Please upload an image."}, status=status.HTTP_400_BAD_REQUEST)

        input_path = None
        try:
            input_path, _ = save_temp_file(image_file, prefix="in_img")
            
            output_filename = f"out_img_{uuid.uuid4().hex}.png"
            output_path = os.path.join(settings.MEDIA_ROOT, output_filename)

            image_steganography.encode_text(input_path, message, output_path)

            return Response({
                "message": "Image encoded successfully",
                "encoded_image_url": request.build_absolute_uri(settings.MEDIA_URL + output_filename)
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        finally:
            if input_path and os.path.exists(input_path):
                os.remove(input_path)

class ImageDecodeView(APIView):
    def post(self, request, *args, **kwargs):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({"error": "No image file provided."}, status=status.HTTP_400_BAD_REQUEST)

        input_path = None
        try:
            input_path, _ = save_temp_file(image_file, prefix="dec_img")
            decoded_message = image_steganography.decode_text(input_path)
            
            return Response({
                "message": "Image decoded successfully",
                "decoded_message": decoded_message
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        finally:
            if input_path and os.path.exists(input_path):
                os.remove(input_path)

class AudioEncodeView(APIView):
    def post(self, request, *args, **kwargs):
        audio_file = request.FILES.get('audio')
        message = request.data.get('message')

        if not audio_file or not message:
            return Response({"error": "Both 'audio' and 'message' are required."}, status=status.HTTP_400_BAD_REQUEST)

        if 'wav' not in audio_file.content_type:
            return Response({"error": "Only WAV audio files are supported."}, status=status.HTTP_400_BAD_REQUEST)

        input_path = None
        try:
            input_path, _ = save_temp_file(audio_file, prefix="in_aud")
            
            output_filename = f"out_aud_{uuid.uuid4().hex}.wav"
            output_path = os.path.join(settings.MEDIA_ROOT, output_filename)

            audio_steganography.encode_text(input_path, message, output_path)

            return Response({
                "message": "Audio encoded successfully",
                "encoded_audio_url": request.build_absolute_uri(settings.MEDIA_URL + output_filename)
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        finally:
            if input_path and os.path.exists(input_path):
                os.remove(input_path)

class AudioDecodeView(APIView):
    def post(self, request, *args, **kwargs):
        audio_file = request.FILES.get('audio')
        if not audio_file:
            return Response({"error": "No audio file provided."}, status=status.HTTP_400_BAD_REQUEST)

        input_path = None
        try:
            input_path, _ = save_temp_file(audio_file, prefix="dec_aud")
            decoded_message = audio_steganography.decode_text(input_path)
            
            return Response({
                "message": "Audio decoded successfully",
                "decoded_message": decoded_message
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        finally:
            if input_path and os.path.exists(input_path):
                os.remove(input_path)

class TTSView(APIView):
    def post(self, request, *args, **kwargs):
        message = request.data.get('message')
        if not message:
            return Response({"error": "No message provided."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            output_filename = f"tts_{uuid.uuid4().hex}.mp3"
            output_path = os.path.join(settings.MEDIA_ROOT, output_filename)

            tts_service.generate_speech(message, output_path)

            return Response({
                "message": "Speech generated successfully",
                "tts_audio_url": request.build_absolute_uri(settings.MEDIA_URL + output_filename)
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)