# Workout Plan Generator

This app makes a weekly workout plan for you. It has two parts:

- **server**: builds the plan
- **ui**: the web page you use

## Before you start

You need:

1. [uv](https://docs.astral.sh/uv/getting-started/installation/), a tool that installs Python for you
2. A Groq API key from [console.groq.com](https://console.groq.com)

## Step 1: Add your API key

1. Open the `server` folder.
2. Create a file named `.env`.
3. Paste this line into it, using your key:

   ```
   GROQ_API_KEY=your-key-here
   ```

## Step 2: Install the packages

Open a terminal in this project folder and run:

```bash
cd server
uv sync
cd ../ui
uv sync
```

You only do this once.

## Step 3: Start the server

In the terminal, run:

```bash
cd server
uv run uvicorn app:app --reload
```

Keep this terminal open. The server is ready when you see it running at http://127.0.0.1:8000.

## Step 4: Start the UI

Open a second terminal and run:

```bash
cd ui
uv run streamlit run app.py
```

Your browser opens the app. If it doesn't, go to http://localhost:8501.

## Step 5: Make a plan

1. Pick your goal, experience level, and days per week.
2. Select the equipment you have.
3. Optional: describe any injuries.
4. Click **Generate plan**.

## Stop the app

Go to each terminal and press `Ctrl + C`.

## Change the AI model (optional)

The default model works without changes. To use another one, add this line to `server/.env`:

```
GROQ_MODEL=openai/gpt-oss-20b
```

Use the full model name from Groq's model list. Then restart the server (`Ctrl + C`, then Step 3).
