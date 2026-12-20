# Vector AI

### Запуск обновлённого приложения

Python 3.11: создайте и активируйте виртуальное окружение, выполните `python -m pip install -r requirements.txt`, затем `python gui.py`. Для проверки: `python -m unittest discover -s tests -v`.

**Чат** — обычная переписка с Ollama или OpenRouter. **Агент** — выберите отдельную папку проекта без секретов, укажите модель, отправьте задачу и просмотрите предлагаемые изменения. Разрешение на чтение запрашивается для каждой задачи, папка привязана к чату до выхода из режима или приложения. **NOCA** — управление отдельной средой NVIDIA через установленный CLI. См. [NOCA.txt](NOCA.txt).

**A desktop chat interface for local Ollama models and OpenRouter.**

Keep your conversations in a desktop app, choose between local and cloud models, and stream responses as they are generated. Vector AI does not bundle Ollama or any AI models: you install and choose them separately.

---

## Contents

- [Install Vector AI](#install-vector-ai)
- [Quick start: a local model](#quick-start-a-local-model)
- [Windows: install Ollama in a custom folder](#windows-install-ollama-in-a-custom-folder)
- [macOS: install Ollama](#macos-install-ollama)
- [Use OpenRouter](#use-openrouter)
- [Chats, thinking, and privacy](#chats-thinking-and-privacy)
- [Data and migration](#data-and-migration)
- [Build and publish](#build-and-publish)
- [Troubleshooting](#troubleshooting)

## Features

- **Local AI** via Ollama or **cloud AI** via OpenRouter.
- Streaming chat, stop button, Markdown, separate saved chats and system prompts.
- Local model discovery at launch and approximately every 30 seconds while the app is open.
- Optional thinking mode where supported; the availability and visible reasoning depend on the selected model and provider.
- Model and prompt panels, themes, adjustable panel opacity, and independent panel text zoom with **Ctrl + mouse wheel**.
- OpenRouter key saved in the operating system credential store rather than in the project or chat files.

> **Before publishing:** Do not upload real API keys, `.env`, `config/`, `data/`, chats or your local installer output. `.gitignore` excludes these paths, but does not remove secrets already committed to Git history. If a key was exposed, revoke/rotate it on OpenRouter and inspect your existing repository history.

## Install Vector AI

### Windows

1. Download `VectorAI-Windows-Setup.exe` from your project's GitHub **Releases** page after the owner has created a release.
2. Run the installer and follow its steps. It installs for your Windows account; Python is not required.
3. Start **Vector AI** from the Start menu. The installer can optionally create a desktop shortcut.

### macOS

1. Download the disk image for your Mac: `VectorAI-macOS-arm64.dmg` for Apple Silicon, or `VectorAI-macOS-x86_64.dmg` for Intel. To check, open Apple menu → **About This Mac**.
2. Open the `.dmg` and drag **VectorAI** into **Applications**.
3. Open it from Applications. Python is not required.

**Signing note:** the included GitHub workflow does not sign or notarize builds. Windows SmartScreen and macOS Gatekeeper can warn about or block unsigned downloads. For a trustworthy public release, the project owner should sign the Windows installer and sign/notarize the Mac application with the appropriate certificates. Do not bypass security warnings for an untrusted download.

> There are no prebuilt binaries in this source archive. See [Build and publish](#build-and-publish) to generate them using GitHub Actions.

## Quick start: a local model

1. Install and launch [Ollama](https://ollama.com/download) for your operating system. Keep it running in the background.
2. Open a **new** PowerShell/Command Prompt window on Windows, or Terminal on macOS. Download a model:

   ```bash
   ollama pull qwen3:8b
   ```

   `ollama` is the program, `pull` downloads a model, and `qwen3:8b` is the model name and tag. The download requires internet access and several GB of disk space. Wait for it to finish.
3. Check that it is installed:

   ```bash
   ollama list
   ```

4. Open Vector AI. Press **+ Чат** (New chat), open **Модели → Ollama** (Models → Ollama), and select the downloaded model. The app checks the configured Ollama server at startup and then approximately every 30 seconds, so a newly downloaded model should appear automatically. If it does not, press the **Ollama** button in that panel and confirm the server address, usually `http://127.0.0.1:11434`.
5. Type a message and press **Enter**. Use **Shift+Enter** for a new line.

A smaller model such as `qwen3:1.7b` can be easier to run on limited hardware. Model names and availability can change; check [Ollama's model library](https://ollama.com/library). Actual speed and memory use depend on model, quantization, context length, GPU, drivers, and other running software. The first response can be slower while the model loads.

## Windows: install Ollama in a custom folder

The official Windows installer is [OllamaSetup.exe](https://ollama.com/download/OllamaSetup.exe). Download it first. Ollama is a separate product and installer, not part of Vector AI.

To choose where **the Ollama program** is installed:

1. Open the folder containing the downloaded `OllamaSetup.exe` in File Explorer.
2. Click the Explorer address bar, type `cmd`, and press **Enter**. Command Prompt opens in that folder.
3. Enter a command such as:

   ```cmd
   .\OllamaSetup.exe /DIR="D:\Ollama\app"
   ```

   `.` means the current folder; `OllamaSetup.exe` is the installer; `/DIR=` selects its application directory. Replace `D:\Ollama\app` with your own destination. Keep the quotes, especially if the path contains spaces. Complete the installer, launch Ollama, and open a **new** terminal window. On supported versions, Ollama exposes `ollama` on your user PATH.
4. Download a model using `ollama pull qwen3:8b`, then use the automatic discovery steps above.

### Important: model storage is separate

`/DIR` changes the Ollama **program** location, not where its downloaded models are stored. Models are usually the much larger files. To choose a model directory, set the user environment variable `OLLAMA_MODELS` to the desired folder **before downloading**. For example, in Command Prompt:

```cmd
mkdir D:\Ollama\models
setx OLLAMA_MODELS "D:\Ollama\models"
```

Then **quit Ollama completely** from its system-tray menu and start it again so it sees the new variable. Open a new terminal, run `ollama pull ...`, and check `ollama list`. Changing this variable does not automatically move existing models; back them up and consult the [official Windows documentation](https://docs.ollama.com/windows) before moving them. `setx` affects future processes, not the already running terminal or Ollama process.

## macOS: install Ollama

1. Download Ollama from [ollama.com/download](https://ollama.com/download), open its installer/disk image, and follow Ollama's instructions to place it in Applications.
2. Start Ollama and allow its setup to make the `ollama` command available if prompted.
3. Open a **new Terminal** window and run:

   ```bash
   ollama pull qwen3:8b
   ollama list
   ```

4. Leave Ollama running, open Vector AI, and select the model under **Модели → Ollama**. The app discovers newly downloaded models as described above.

If Terminal says `ollama: command not found`, finish Ollama's first-run setup and reopen Terminal. For macOS-specific setup, consult [Ollama's macOS documentation](https://docs.ollama.com/macos).

## Use OpenRouter

1. Create your own account at [OpenRouter](https://openrouter.ai/) and create an API key in your account's key management page. Check billing, credit limits, model availability and privacy settings before use.
2. In Vector AI, click **Настройки** (Settings), then **OpenRouter API key**.
3. Paste **your own** key into the masked field and press **Сохранить** (Save). The button **Удалить ключ** (Remove key) deletes the saved key. Saving/removing a key takes effect immediately, even if you later cancel the main settings window.
4. Under **Модели → API** (Models → API), select a model. To add one, press **+ Добавить** (Add) and enter a unique short key, the exact OpenRouter model ID (for example `openai/gpt-4o-mini`), and a display label. IDs and prices can change; confirm them in OpenRouter's model catalog.
5. Start a chat and send a message. Prompts and recent chat context are sent to OpenRouter. Cloud requests, including reasoning tokens where applicable, may incur charges. A model labelled free can still be unavailable or subject to limits.

### Where is the key kept?

On Windows or macOS, Vector AI attempts to use the OS credential store (Windows Credential Manager / macOS Keychain) through `keyring`. The key is not written to `config.json`, chats, the repository, or the built installer. A working system credential store is required to save a key in the GUI; an error is shown if storage fails. On Linux, a working Secret Service keyring is required for GUI storage.

Advanced/development fallback: `OPENROUTER_API_KEY` can be set in the environment, or in a private `.env` in Vector AI's data directory. A key saved in the OS credential store takes precedence. Removing the saved key does **not** remove an environment variable or `.env` entry. Never commit either a real `.env` or a key, and never embed your key in source code.

## Chats, thinking, and privacy

- **Models** and **Prompts** are separate tabs on the right. Models are separated into API and Ollama.
- **Thinking** is a toggle when the selected model/provider can expose it. OpenRouter support is determined from its model catalog; the control may be hidden while metadata is unavailable or when a model does not expose controls. Some models require reasoning or do not reveal reasoning text. For Ollama, support depends on its version and model. The text can be expanded in the chat when returned.
- Thinking text returned by a provider is saved in the local chat file. The app does not resend that text in subsequent chat history. Some advanced provider features that require replaying special reasoning metadata are not implemented.
- The selected system prompt and recent user/assistant messages are sent with each request, up to the configured history limit. Local requests go to your configured Ollama server. A remote Ollama address receives the request over the network. OpenRouter requests go to OpenRouter and its upstream providers.
- Image attachments are referenced by local path; keep the file in place and use a vision-capable model. Images and text are transmitted to the chosen provider on the next request.
- A generated reply may continue briefly after **Stop** while a network read times out. The received part is saved. The app does not store a copy of an image attachment.

## Data and migration

Installed/frozen builds keep user data outside the program directory:

| Platform | Data folder |
| --- | --- |
| Windows | `%LOCALAPPDATA%\VectorAI` |
| macOS | `~/Library/Application Support/VectorAI` |
| Linux frozen build | `$XDG_DATA_HOME/VectorAI` or `~/.local/share/VectorAI` |

Chats are under `data/chats/`; settings are under `config/`. Uninstalling the program does not intentionally delete that user data. Back up your data folder regularly. On macOS, in Finder use **Go → Go to Folder…** to open the path above.

For migration from the earlier Python/source version, close both apps, back up the old project, then copy its `data/chats/` into the installed version's `data/chats/`. If you also copy the old `config/config.json`, review model IDs, wallpaper paths and any private information before starting the new app. Absolute image/wallpaper paths may no longer work. API keys previously stored in `.env` must be re-entered in Settings; do not copy that file to GitHub. The source version continues to store its data next to `gui.py` unless `VECTORAI_DATA_DIR` is set.

## Build and publish

The project includes a GitHub Actions workflow. PyInstaller is **not a cross-compiler**: Windows packages are built on Windows runners and Mac packages on the corresponding Mac runners.

### Put the project on GitHub

1. Create a new empty GitHub repository.
2. Upload the **contents** of this project folder, including the hidden `.github` directory and `.gitignore`. Do not upload existing `data/`, `config/`, `.env`, API keys or your virtual environment.
3. Check the uploaded file list and repository history for secrets. `.gitignore` does not protect files that were already tracked. If you exposed a key, revoke it.
4. In GitHub, open **Actions → Build desktop installers → Run workflow**. Enable Actions if prompted.
5. After all jobs finish, open that workflow run and download its **Artifacts**: Windows x64, macOS Apple Silicon, and macOS Intel. Artifacts are temporary GitHub downloads; check your repository's retention settings. Builds can fail if runner availability or dependencies change, so inspect job logs.

To create a public GitHub Release automatically, push a version tag such as `v1.0.0`. Once all three build jobs succeed, the workflow creates a release and attaches the installer and disk images. The workflow requires permission to write repository contents for the release job. The bundled Inno Setup display version is currently set in `packaging/windows/installer.iss`; update it when releasing a new version.

The Windows package is a compressed Inno Setup installer around a PyInstaller one-directory app. macOS uses a compressed `.dmg`. Qt and Python still take significant space; actual download/install sizes vary by platform and dependencies. Ollama and model weights are **not** included. Builds are not signed or notarized by this workflow.

### Build locally from source

Python 3.11 is recommended. In the project folder:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe gui.py
```

macOS / Linux:

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python gui.py
```

To produce distributable builds, use the platform-specific PyInstaller commands in `.github/workflows/build.yml`. Windows also requires Inno Setup 6; macOS uses the built-in `hdiutil`. Build on the target platform. The source application can also run on Linux with the required Qt platform libraries and a graphical desktop, but this workflow does not produce a Linux installer.

### Run tests

```bash
python -m unittest discover -s tests -v
```

For headless testing, set `QT_QPA_PLATFORM=offscreen` first. The included tests use an isolated temporary data directory and a simulated Ollama server; they do not verify real model inference, actual Windows/macOS installers, signing, or a real OpenRouter account.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `No module named markdown` | Install `requirements.txt` using the same Python environment used to launch the source app. Installed builds do not need Python. |
| `ollama` not found | Finish installing Ollama, start it, then open a new terminal. Check the program path. |
| Model not listed | Run `ollama list`, ensure Ollama is running, wait up to 30 seconds, and check the server address via the Ollama button. |
| Connection refused | Check Ollama and `http://127.0.0.1:11434`; a custom server must be reachable from this machine. |
| First response times out | Loading a large model can take time. Check Ollama, close memory-heavy programs, try a smaller model and retry. |
| OpenRouter authentication error | Re-enter your own key in Settings; check that it is valid and that the model/account is available. |
| Key cannot be saved | Unlock or repair your operating system credential store. An environment variable is an advanced fallback. |
| Mac/Windows blocks the installer | These workflows produce unsigned builds; verify the source and use a properly signed/notarized release. |
| No thinking text | The selected model/provider may not return visible reasoning, even when reasoning is enabled. |

## Third-party software

Vector AI uses Python, PySide6/Qt, the OpenAI Python SDK, Markdown, Bleach and keyring. Ollama and the individual models are separate third-party software. Review each dependency's license, Qt/PySide6 distribution obligations and each model's license before distributing your own builds.
