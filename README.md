# AI Meeting Assistant

A beginner-friendly Streamlit app that turns meeting notes into a simple report.

## What Version 1 can do

- Accept pasted meeting notes
- Accept uploaded `.txt` files
- Generate a short meeting summary
- Detect likely action items
- Detect likely decisions
- Show useful keywords
- Download the report as a Markdown file

This version does not require an API key. It uses local Python text-processing rules so you can learn the basic structure first.

## How to run it

Open a terminal in this folder, then run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will open the app in your browser.

## How the project is organized

```text
AI Meeting Assistant/
|-- app.py              # Main Streamlit app
|-- requirements.txt    # Python packages the app needs
`-- README.md           # Beginner instructions
```

## Important beginner idea

Streamlit reruns your Python file whenever the user interacts with the app. That means the file is both your app layout and your app logic.

## Next Version Ideas

- Add real audio transcription
- Add OpenAI-powered summaries
- Save previous meeting reports
- Add speaker detection
- Export to PDF or Word

