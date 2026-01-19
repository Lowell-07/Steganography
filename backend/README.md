# SteganoSpeech Backend

A production-ready Django backend for Image and Audio Steganography.

## Features
- **Image Steganography**: Uses LSB with NumPy vectorization (Fast & RGB preserving).
- **Audio Steganography**: Supports 16-bit WAV files (modifies LSB sample-accurately).
- **UTF-8 Support**: Full Unicode support for encoded messages.
- **Security**: 10MB upload limit, input validation, and secure temporary file handling.
- **Storage Management**: Automated cleanup via management command.

## API Endpoints

### 1. Image Encode
- **URL**: `/api/encode/image/`
- **Method**: `POST`
- **Body**: `multipart/form-data`
  - `image`: The carrier image file.
  - `message`: Text message to hide.
- **Response**: `200 OK` with `encoded_image_url`.

### 2. Image Decode
- **URL**: `/api/decode/image/`
- **Method**: `POST`
- **Body**: `multipart/form-data`
  - `image`: The image file containing a hidden message.
- **Response**: `200 OK` with `decoded_message`.

### 3. Audio Encode
- **URL**: `/api/encode/audio/`
- **Method**: `POST`
- **Body**: `multipart/form-data`
  - `audio`: WAV file.
  - `message`: Text message to hide.
- **Response**: `200 OK` with `encoded_audio_url`.

### 4. Audio Decode
- **URL**: `/api/decode/audio/`
- **Method**: `POST`
- **Body**: `multipart/form-data`
  - `audio`: WAV file.
- **Response**: `200 OK` with `decoded_message`.

## Setup & Execution

### Prerequisites
- Python 3.10+
- NumPy, Pillow, Django, DRF, gTTS

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Server
```bash
python manage.py runserver
```

### Cleanup Old Files
To delete files older than 24 hours:
```bash
python manage.py cleanup_files
```

### Run Tests
```bash
python manage.py test SteganoSpeech
```
