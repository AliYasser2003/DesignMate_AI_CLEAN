# DesignMate AI

DesignMate AI is an **AI-powered interior design assistant** that helps users plan, decorate, and optimize rooms with smart AI suggestions. It combines a **Flutter frontend** with a **Flask backend**
to provide interactive and personalized room design experiences.

## Project Structure

- `frontend_flutter/` – Flutter app code
- `backend_flask_ai/` – Python/Flask backend
- `.gitignore` – Git ignore rules for frontend/backend files
- `README.md` – This file

## Features

- **AI-Powered Room Analysis** – Detects room type, style, and colors to provide smart design insights.
- **Interactive Moodboard** – Drag-and-drop interface for designing and customizing rooms.
- **Pixel-Based Measurement** – Ensures accurate furniture placement using precise room dimensions.
- **Shopping System** – Integrated with user authentication, storage, and checkout for a seamless shopping experience.

## Requirements

- Flutter SDK
- Python 3.x
- Dependencies listed in:
  - `requirements.txt` (backend)
  - `pubspec.yaml` (frontend)

## Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone https://github.com/AliYasser2003/DesignMate_AI_CLEAN.git
   cd DesignMate_AI_CLEAN
   ```
2. **Set up and run the backend:**
   ```bash
   cd backend_flask_ai
   pip install -r requirements.txt
   python app.py
   ```

3. **Set up and run the frontend:**
   ```bash
   cd ../frontend_flutter
   flutter pub get
   flutter run
   ```
   Note: Large model files (e.g., .glb, .pth) may exceed GitHub’s recommended size.
   Make sure you have sufficient disk space. 
   
