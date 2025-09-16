# Fresh Juice Connection – Streamlit Dashboard

Ready-to-run Streamlit app. Pre-mapped columns were inferred from your `TFC_0_3.xlsx` (see `schema_config.json`).

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

Upload your XLSX in the sidebar and pick the correct sheet (defaults to the detected one).

## Deploy on GitHub + Streamlit Cloud
- Commit this directory to GitHub.
- In Streamlit Cloud, set `schema_config.json` as a file (kept in repo), then deploy.
