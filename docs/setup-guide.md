# Setup guide

## Requirements
- Python 3.11 or newer
- Git
- A terminal

## Install
```bash
git clone https://github.com/expertsekhar/AI-Agents.git
cd AI-Agents
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`.

## Run the example
```bash
python -m examples.simple_agent
```

## Run tests
```bash
pytest
ruff check .
```

The initial example uses a deterministic demonstration planner and requires no API key. Provider integrations can be added later behind the same planner interface.
