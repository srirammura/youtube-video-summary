# YouTube Video Summarizer (Django)

This project turns any public YouTube video into a concise AI-generated report. It uses Django for the web interface, the YouTube Transcript API for captions, and OpenAI for summarisation.

## Features
- Paste a YouTube link and receive a structured summary (abstract, key takeaways, highlights, topics).
- Displays metadata fetched from YouTube (title, author).
- A personal “About the Builder” section that showcases the author’s AI background.
- Modular code layout with services for metadata, transcript retrieval, and summarisation.

## Prerequisites
- Python 3.10+
- Access to an OpenAI API key
- A YouTube video that provides subtitles (auto-generated are fine)

## Local Setup
```bash
git clone https://github.com/srirammura/youtube-video-summary.git
cd youtube-video-summary
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Create a `.env` in the project root (not committed) with values similar to:
```
SECRET_KEY=replace_me
DEBUG=1
ALLOWED_HOSTS=127.0.0.1,localhost
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

Then run the app:
```bash
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000 and paste a YouTube link. If the video has subtitles, the summary will appear on the same page.

## Production Checklist
- Set `DEBUG=0` and configure `ALLOWED_HOSTS` with your domain.
- Use a managed PostgreSQL/MySQL database or provision your own.
- Run `python manage.py collectstatic` and serve `/static/` via your web server.
- Use Gunicorn (or uvicorn) behind Nginx or a PaaS (Render, Fly.io, etc.).
- Turn on HTTPS (Let’s Encrypt if self-hosted).

## Project Layout
```
youtube-video-summary/
├── manage.py
├── requirements.txt
├── yt_summary/        # Django project settings
├── summary/           # App: views, forms, services, author profile content
├── templates/         # Django templates
└── static/            # Static assets (portrait, css, etc.)
```

## Author Section
The landing page includes an “About” panel that highlights:
- Core AI & engineering skills
- Data stack & frameworks
- Startup experiences using AI (NURSD, Electric Hydrogen, Saarthi.ai)

To update the biography, edit `summary/content.py`.

## Notes
- You must supply your own OpenAI key; charges will apply per API use.
- Not all YouTube videos expose transcripts; the app will display an error if caption retrieval fails.

## License
MIT (see `LICENSE` if you add one). Otherwise, default copyright © Sriram Muralidharan.


