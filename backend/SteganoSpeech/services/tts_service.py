from gtts import gTTS
import os

def generate_speech(text, output_filepath):
    """
    Generates speech from text and saves it as an MP3 file.
    Args:
        text (str): The text to convert to speech.
        output_filepath (str): The full path where the MP3 file will be saved.
    """
    try:
        tts = gTTS(text=text, lang='en')
        tts.save(output_filepath)
        print(f"Speech generated successfully and saved to {output_filepath}")
    except Exception as e:
        print(f"Error generating speech: {e}")
        raise e