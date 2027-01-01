# College Problem Riser — Streamlit

## Run locally

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Upload this folder's files to a GitHub repository.
2. Open https://share.streamlit.io/ and sign in with GitHub.
3. Choose **Create app**, select the repository and branch, and set the main file path to `app.py`.
4. Select **Deploy**.

## Important prototype limitation

This starter stores complaints in Streamlit session memory. Data can disappear when sessions restart and is not shared between users. Before real public use, connect a persistent database and protect the Admin Panel with authentication.
