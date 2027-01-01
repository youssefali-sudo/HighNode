# HighNode Windows Desktop

Native Windows desktop client for the first-party HighNode API, with explicit Local / Auto / Online routing selection and separate consent controls for remote chat text and local knowledge excerpts.

## Run
Install Python 3.11+, then run:
```powershell
py -3.11 -m pip install pyinstaller keyring
py -3.11 desktop/main.py
```

Default engine URL: `http://127.0.0.1:8000`. Remote endpoints require HTTPS. The API token is stored in Windows Credential Manager through Python keyring; the API URL is stored in `%APPDATA%\HighNode\settings.json`.

## Build
GitHub Actions workflow `.github/workflows/windows-desktop.yml` builds a portable x64 `HighNode-AI.exe` and uploads artifact `highnode-windows-x64`. This first build is unsigned and is not a Microsoft Store installer.

## Privacy and routing

The chat panel lets the user choose `local`, `auto`, or `online`. Auto tries the configured local model first. Sending conversation text to an online provider requires the separate remote-consent checkbox. Sending local SUSU666 knowledge excerpts requires both the knowledge checkbox and the additional remote-knowledge consent checkbox. These settings apply to each request and default to off.

## Engine requirements
Start the HighNode API from the repository root with `uvicorn api.app:app --host 127.0.0.1 --port 8000`, configure `HighNode_AI_API_KEY`, and point `HighNode_AI_CHECKPOINT` to a compatible local checkpoint. A checkpoint must actually exist and load: the 10B config is currently a blueprint, not trained weights. Without loaded weights, health reports `model_not_loaded` and chat cannot generate responses.
