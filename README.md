Meeting Summarizer

This project, "Meeting Summarizer," is an automated tool designed to process meeting audio files. It transcribes the audio into text and then uses that transcript to generate a concise summary.

Features

Audio Transcription: Converts spoken audio into text using the SpeechRecognition library with the Google Web Speech API.

Meeting Summarization: Generates concise summaries from transcripts using the Hugging Face Inference API with the facebook/bart-large-cnn model.

Web Interface: A simple frontend for uploading audio files and viewing the processed results.

Architecture

The system consists of three core components:

Backend Service (Flask): Manages the workflow, handles audio uploads, and orchestrates calls to ASR and LLM.

Automatic Speech Recognition (ASR) (SpeechRecognition with Google Web Speech API): Handles the audio-to-text conversion. No API key is required for basic usage.

Large Language Model (LLM) (Hugging Face Inference API - facebook/bart-large-cnn): This reliable summarization model analyzes the transcript to generate a summary.

Setup and Installation

To set up and run this project locally, follow these steps:

1. Clone the Repository

git clone <your-repository-url>
cd <your-project-folder>


2. Set Up Python Environment

It is recommended to use a virtual environment:

python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate


3. Install Dependencies

Install the required Python packages:

pip install -r requirements.txt


4. Set Hugging Face API Token

This project uses the Hugging Face Inference API, which requires an API token. For security, do NOT hardcode your token in the code. Instead, set it as an environment variable in your terminal before running the application.

On Windows (Command Prompt - cmd.exe):

set HF_API_TOKEN=YOUR_HUGGING_FACE_API_TOKEN


On Windows (PowerShell):

$env:HF_API_TOKEN="YOUR_HUGGING_FACE_API_TOKEN"


On macOS/Linux (Bash/Zsh):

export HF_API_TOKEN="YOUR_HUGGING_FACE_API_TOKEN"


Replace YOUR_HUGGING_FACE_API_TOKEN with your actual token from Hugging Face Settings. You will need to set this in each new terminal session.

5. Run the Backend

Start the Flask backend server:

python app.py


The backend will run on http://127.0.0.1:5001/.

Usage

Access the Frontend: Open your web browser and navigate to http://127.0.0.1:5001/.

Upload Audio: Use the "Choose File" button to select an audio file (e.g., WAV).

Summarize: Click the "Upload and Summarize" button. The application will transcribe the audio and then generate a summary, which will be displayed on the page.

Note on Action Items

The primary LLM requirement for this project is summarization. This app uses the facebook/bart-large-cnn model, which is a highly reliable, free-tier model specifically for summarization. It does not support instruction-following, so it cannot extract action items. The app will return a message indicating this in the "Action Items" field.

Project Structure

app.py: The Flask backend application, handling API endpoints, ASR, and LLM integration.

requirements.txt: Lists all Python dependencies.

index.html: The frontend web interface for user interaction.

uploads/: Directory for temporarily storing uploaded audio files.

README.md: This setup and documentation file.