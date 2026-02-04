# Kalshi AI Market Alert Tool

A production-grade background daemon that monitors Kalshi for new AI-related markets and sends instant SMS alerts.

## Features
-   **Robust Monitoring**: Polls Kalshi API with exponential backoff and retry logic.
-   **Production Ready**: Uses `pydantic` for configuration, `uv` for dependency management, and handles signals for graceful shutdown.
-   **Keywords**: Monitor a vast array of AI topics (GPT, LLM, Nvidia, etc.).
-   **Alerts**: Integration with Textbelt for SMS (easy setup).

## Installation

### Prerequisites
-   Python 3.10+
-   `uv` (fast Python package manager)

1.  **Clone**:
    ```bash
    git clone <repo-url>
    cd kalshi-alert
    ```

2.  **Install Dependencies**:
    ```bash
    uv sync
    ```

3.  **Configuration**:
    Copy the example config:
    ```bash
    cp .env.example .env
    ```
    Edit `.env`:
    -   `TEXTBELT_PHONE`: Your phone number (e.g., `+15550001234`).
    -   `TEXTBELT_KEY`: `textbelt` (for free daily SMS) or your paid key.

## Usage

### Run Manually
```bash
uv run main.py
```

### Run as a System Service (Linux Production)
To keep this running 24/7 in the background with auto-restart on failure:

1.  **Create Service File**:
    Edit `/etc/systemd/system/kalshi-alert.service`:
    ```ini
    [Unit]
    Description=Kalshi AI Market Alert Service
    After=network.target

    [Service]
    User=abhinav
    WorkingDirectory=/home/abhinav/projects/kalshi-alert
    ExecStart=/home/abhinav/.cargo/bin/uv run main.py
    # OR if you just want to use the virtualenv python directly:
    # ExecStart=/home/abhinav/projects/kalshi-alert/.venv/bin/python main.py
    Restart=always
    RestartSec=10

    [Install]
    WantedBy=multi-user.target
    ```

2.  **Enable and Start**:
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl enable kalshi-alert
    sudo systemctl start kalshi-alert
    ```

3.  **Check Status**:
    ```bash
    sudo systemctl status kalshi-alert
    journalctl -u kalshi-alert -f
    ```

## Development
-   **Add Dependency**: `uv add <package>`
-   **Update Config**: Modify `config.py` or `.env`.
