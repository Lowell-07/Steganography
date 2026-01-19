import numpy as np
from PIL import Image
import os

def encode_text(image_path, text, output_path):
    """
    Encodes text into an image using LSB steganography with NumPy vectorization.
    Supports RGB images and UTF-8 encoding.
    """
    img = Image.open(image_path).convert("RGB")
    data = np.array(img)
    
    # Convert message to bit array (UTF-8)
    # Adding a null terminator (0x00) or a specific delimiter
    # Using #END# as requested by user's established pattern, but encoded properly
    message = text + "#END#"
    message_bytes = message.encode('utf-8')
    message_bits = np.unpackbits(np.frombuffer(message_bytes, dtype=np.uint8))
    
    flattened = data.flatten()
    
    if len(message_bits) > len(flattened):
        raise ValueError(f"Message is too long. Capacity: {len(flattened)//8} bytes, required: {len(message_bytes)} bytes.")

    # Apply LSB: Clear current LSB and OR with message bit
    flattened[:len(message_bits)] = (flattened[:len(message_bits)] & 254) | message_bits
    
    # Reshape and save
    encoded_data = flattened.reshape(data.shape)
    encoded_img = Image.fromarray(encoded_data.astype(np.uint8), 'RGB')
    encoded_img.save(output_path, format='PNG') # Always PNG to avoid compression artifacts

def decode_text(image_path):
    """
    Decodes text from an image using LSB steganography with NumPy.
    """
    img = Image.open(image_path).convert("RGB")
    data = np.array(img)
    
    # Extract LSBs from all pixels
    lsbs = (data.flatten() & 1).astype(np.uint8)
    
    # Pack bits into bytes
    bits_to_read = (len(lsbs) // 8) * 8
    message_bytes = np.packbits(lsbs[:bits_to_read])
    
    try:
        # Since we don't know the exact length, we read until the delimiter
        # but we can try to decode the whole thing and search for the delimiter
        full_content = message_bytes.tobytes()
        
        # We need to find the delimiter #END#
        delimiter = "#END#".encode('utf-8')
        end_idx = full_content.find(delimiter)
        
        if end_idx != -1:
            return full_content[:end_idx].decode('utf-8')
        else:
            # Maybe it corrupted or partially decoded
            return ""
    except UnicodeDecodeError:
        return ""