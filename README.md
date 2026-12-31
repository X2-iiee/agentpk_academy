# Pakistan Academic Guide AI Agent

A Streamlit academic guidance assistant for Pakistani universities, colleges and institutes. It uses the Groq API to generate structured institute guides and answer follow-up questions in a persistent chat session.

> **Important limitation:** This starter application does not browse the live web or retrieve official institute documents. It is an AI-generated guidance tool, not an authoritative admissions database. Always verify current details with the institute and HEC.

## Features

- Search for any Pakistani university, college or academy by name.
- Quick-select popular institutes.
- Optional city or campus focus.
- Structured reports covering recognition, programs, admissions, tests, fees, scholarships, campus facilities and career support.
- Follow-up chat that retains the current institute conversation.
- Token streaming for responses.
- Groq model selector: `openai/gpt-oss-120b` (default) and `llama-3.3-70b-versatile`.
- Local `.env` and Streamlit Community Cloud secrets support.
- Friendly handling for missing keys, rate limits and connection errors.

## Repository files

```text
pakistan-academic-ai-agent/
├── app.py
├── agent.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Requirements

- Python 3.11 or newer
- A Groq API key
- Internet connection

## Run locally

1. Download or clone this repository:

   ```bash
   git clone https://github.com/YOUR-USERNAME/pakistan-academic-ai-agent.git
   cd pakistan-academic-ai-agent
   ```

2. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS/Linux**
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and replace the example value with your real Groq key:

   ```env
   GROQ_API_KEY=gsk_your_real_key_here
   ```

   Never upload `.env` or share your API key publicly.

5. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload the six files in this project.
2. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Select **Create app**, choose your repository, branch and `app.py` as the main file.
4. Open the app's **Settings → Secrets** section.
5. Add the following, replacing the value with your real key:

   ```toml
   GROQ_API_KEY = "gsk_your_real_key_here"
   ```

6. Save the secrets and deploy/reboot the app.

Do not commit `.streamlit/secrets.toml`; it is excluded by `.gitignore`.

## Using the app

1. Enter an institute name or select one from the sidebar.
2. Optionally enter a city/campus to narrow the report.
3. Select a Groq model in the sidebar.
4. Click **Generate academic guide**.
5. Ask follow-up questions in the chat box.

For more precise answers, specify the program and admission year, for example: "BS Computer Science admissions for 2027 at NUST Islamabad."

## Accuracy and responsible use

- Fees, merit formulas, entry-test requirements, deadlines and program availability can change every year.
- Recognition may vary by campus, program and accreditation body. Verify the exact campus and program.
- The assistant may be incomplete or mistaken. Do not make payment, application or enrollment decisions based only on its output.
- Confirm information on official institute admissions pages and the HEC website: [https://www.hec.gov.pk/](https://www.hec.gov.pk/).

## Troubleshooting

**"Groq API key not found"**
- Local: ensure `.env` is in the same folder as `app.py` and contains `GROQ_API_KEY=...`.
- Streamlit Cloud: add `GROQ_API_KEY` in the app's Secrets settings and reboot the app.

**HTTP 429 / rate limit**
- Wait and retry. Check your Groq account's usage and rate limits.

**Model error**
- Confirm the model ID is currently available to your Groq account. Model availability can change; update the model list in `app.py` if Groq retires or renames a model.

## License

Add a license file if you intend to distribute or modify this project publicly.
