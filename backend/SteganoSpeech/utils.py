import os
import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta

def save_temp_file(uploaded_file, prefix="tmp"):
    """
    Saves an uploaded file to the MEDIA_ROOT and returns the full path and filename.
    Includes basic size validation.
    """
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE:
        raise ValidationError(f"File size exceeds the limit of {settings.MAX_UPLOAD_SIZE / (1024*1024)}MB.")

    ext = os.path.splitext(uploaded_file.name)[1]
    # Use UUID to prevent filename collisions
    filename = f"{prefix}_{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.MEDIA_ROOT, filename)
    
    with open(path, 'wb+') as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)
            
    return path, filename

def cleanup_old_files(hours=24):
    """
    Deletes files in MEDIA_ROOT older than the specified number of hours.
    """
    now = datetime.now()
    threshold = now - timedelta(hours=hours)
    
    for filename in os.listdir(settings.MEDIA_ROOT):
        file_path = os.path.join(settings.MEDIA_ROOT, filename)
        if os.path.isfile(file_path):
            file_creation_time = datetime.fromtimestamp(os.path.getctime(file_path))
            if file_creation_time < threshold:
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"Error deleting {file_path}: {e}")
