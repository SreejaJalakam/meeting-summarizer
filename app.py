import os
from flask import Flask, request, jsonify, send_from_directory
import speech_recognition as sr
import requests  # For Hugging Face API
import json

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- Hugging Face API Configuration ---
# MODEL UPDATED to the most reliable free-tier summarization model.
# Note: This model ONLY summarizes; it cannot extract action items.
HUGGING_FACE_API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
# This securely gets the API token from an environment variable set by the user.
HUGGING_FACE_API_TOKEN = os.getenv("HF_API_TOKEN")
HEADERS = {"Authorization": f"Bearer {HUGGING_FACE_API_TOKEN}"}
# ---

@app.route('/')
def index():
    """Serves the main HTML page."""
    return send_from_directory('.', 'index.html')

def transcribe_audio(filepath):
    """
    Transcribes the audio file at the given filepath using Google's Web Speech API.
    """
    r = sr.Recognizer()
    with sr.AudioFile(filepath) as source:
        audio = r.record(source)  # read the entire audio file

    try:
        # Uses Google's free default API key for transcription
        transcript = r.recognize_google(audio)
        return transcript
    except sr.UnknownValueError:
        print("Google Speech Recognition could not understand audio")
        return None
    except sr.RequestError as e:
        print(f"Could not request results from Google Speech Recognition service; {e}")
        return None

def summarize_and_extract_action_items(transcript):
    """
    Calls the Hugging Face API with the transcript to get a summary.
    This model (bart-large-cnn) cannot extract action items.
    """
    if not HUGGING_FACE_API_TOKEN:
        print("HF_API_TOKEN environment variable not set.")
        return {
            "summary": "Hugging Face API token not set. Please set the HF_API_TOKEN environment variable.",
            "action_items": []
        }
        
    # This model is a pure summarization model.
    # It does not take instructions or prompts, just the raw text to summarize.
    payload = {
        "inputs": transcript,
        "parameters": {
            "max_length": 150,  # Max length of the summary
            "min_length": 30,
            "do_sample": False
        }
    }

    try:
        response = requests.post(HUGGING_FACE_API_URL, headers=HEADERS, json=payload, timeout=45)
        response.raise_for_status()  # Raise an exception for HTTP errors (4xx, 5xx)
        
        data = response.json()
        
        # This model returns a DIFFERENT format: [{"summary_text": "..."}]
        if data and isinstance(data, list) and len(data) > 0 and 'summary_text' in data[0]:
            summary = data[0]['summary_text']
            
            # We return an empty list for action items because this model can't create them.
            return {
                "summary": summary,
                "action_items": ["Action item extraction not supported by this model."]
            }
        else:
            print(f"Unexpected API response format: {data}")
            return {"summary": "Failed to generate summary from Hugging Face API.", "action_items": []}

    except requests.exceptions.RequestException as e:
        print(f"Error calling Hugging Face API: {e}")
        if e.response:
            print(f"Response status code: {e.response.status_code}")
            print(f"Response body: {e.response.text}")
            if e.response.status_code == 401:
                return {"summary": "Authentication error. Check if your HF_API_TOKEN is correct.", "action_items": []}
            if e.response.status_code == 404:
                return {"summary": "Model not found. The API URL may be incorrect or the model is unavailable.", "action_items": []}
            if e.response.status_code == 503:
                 return {"summary": "Model is loading. Please try again in 20-30 seconds.", "action_items": []}
        return {"summary": f"Error connecting to Hugging Face API: {e}", "action_items": []}
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return {"summary": f"An unexpected error occurred: {e}", "action_items": []}


@app.route('/upload-audio', methods=['POST'])
def upload_audio():
    """
    Handles the audio file upload, processes it, and returns the results.
    """
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if audio_file:
        filepath = os.path.join(UPLOAD_FOLDER, "uploaded_meeting.wav") # Use a consistent filename
        audio_file.save(filepath)

        # 1. Transcribe Audio
        transcript_text = transcribe_audio(filepath)
        
        if transcript_text:
            # 2. Summarize
            llm_output = summarize_and_extract_action_items(transcript_text)
            
            summary_text = llm_output.get("summary", "No summary generated.")
            action_items = llm_output.get("action_items", [])
            
            # 3. Return all data to the frontend
            return jsonify({
                "message": "Audio processed successfully",
                "transcript": transcript_text,
                "summary": summary_text,
                "action_items": action_items
            }), 200
        else:
            return jsonify({"error": "Failed to transcribe audio"}), 500

if __name__ == '__main__':
    # Use port 5001 as specified in the README
    app.run(debug=True, port=5001)

