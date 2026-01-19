import wave
import numpy as np
import os

def encode_text(audio_path, text, output_path):
    """
    Encodes text into a WAV audio file using LSB steganography.
    Handles 16-bit samples correctly by modifying only the LSB of the sample.
    """
    with wave.open(audio_path, 'rb') as song:
        params = song.getparams()
        # Read frames as bytes
        frame_bytes = bytearray(song.readframes(song.getnframes()))
    
    # Each sample's size in bytes
    sample_width = params.sampwidth
    
    # Convert message to bit array (UTF-8)
    message = text + "#END#"
    message_bytes = message.encode('utf-8')
    message_bits = np.unpackbits(np.frombuffer(message_bytes, dtype=np.uint8))
    
    # Capacity check: one bit per sample
    total_samples = len(frame_bytes) // sample_width
    if len(message_bits) > total_samples:
        raise ValueError(f"Audio too short. Capacity: {total_samples//8} bytes, required: {len(message_bytes)} bytes.")

    # Modify only the LSB of each sample
    for i, bit in enumerate(message_bits):
        # The LSB of the sample is at index i * sample_width (assuming little-endian WAV)
        # WAV files are standard little-endian for PCM 16-bit
        target_byte_idx = i * sample_width
        frame_bytes[target_byte_idx] = (frame_bytes[target_byte_idx] & 254) | bit

    with wave.open(output_path, 'wb') as fd:
        fd.setparams(params)
        fd.writeframes(frame_bytes)

def decode_text(audio_path):
    """
    Decodes text from a WAV audio file using LSB steganography.
    """
    with wave.open(audio_path, 'rb') as song:
        params = song.getparams()
        frame_bytes = bytearray(song.readframes(song.getnframes()))
    
    sample_width = params.sampwidth
    total_samples = len(frame_bytes) // sample_width
    
    # Extract LSB from each sample
    lsbs = []
    for i in range(total_samples):
        # Byte at sample start is the LSB byte in little-endian WAV
        lsbs.append(frame_bytes[i * sample_width] & 1)
    
    lsbs = np.array(lsbs, dtype=np.uint8)
    
    # Pack bits into bytes
    bits_to_read = (len(lsbs) // 8) * 8
    message_bytes = np.packbits(lsbs[:bits_to_read])
    
    try:
        full_content = message_bytes.tobytes()
        delimiter = "#END#".encode('utf-8')
        end_idx = full_content.find(delimiter)
        
        if end_idx != -1:
            return full_content[:end_idx].decode('utf-8')
        return ""
    except UnicodeDecodeError:
        return ""