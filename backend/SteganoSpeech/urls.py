from django.urls import path
from . import views

urlpatterns = [
    path('encode/image/', views.ImageEncodeView.as_view(), name='encode_image'),
    path('decode/image/', views.ImageDecodeView.as_view(), name='decode_image'),
    path('encode/audio/', views.AudioEncodeView.as_view(), name='encode_audio'),
    path('decode/audio/', views.AudioDecodeView.as_view(), name='decode_audio'),
    path('tts/', views.TTSView.as_view(), name='tts'),
]