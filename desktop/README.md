# SUPY AI Windows Desktop

Native Windows desktop client for the first-party SUPY AI API. No browser UI and no external model-provider fallback.

## Run
Install Python 3.11+, then run:
```powershell
py -3.11 -m pip install pyinstaller keyring
py -3.11 desktop/main.py
```

Default engine URL: `http://127.0.0.1:8000`. Remote endpoints require HTTPS. The API token is stored in Windows Credential Manager through Python keyring; the API URL is stored in `%APPDATA%\SUPY AI\settings.json`.

## Build
GitHub Actions workflow `.github/workflows/windows-desktop.yml` builds a portable x64 `SUPY-AI.exe` and uploads artifact `supy-ai-windows-x64`. This first build is unsigned and is not a Microsoft Store installer.

## Engine requirements
Start the SUPY API from the repository root with `uvicorn api.app:app --host 127.0.0.1 --port 8000`, configure `SUPY_AI_API_KEY`, and point `SUPY_AI_CHECKPOINT` to a compatible local checkpoint. A checkpoint must actually exist and load: the 10B config is currently a blueprint, not trained weights. Without loaded weights, health reports `model_not_loaded` and chat cannot generate responses.
