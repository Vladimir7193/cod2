# Crypto Scanner

Production-ready event-driven crypto scanner scaffold for BTCUSDT perpetual research, backtesting, and paper scanning.

## Quick start

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Project layout

- configs/ runtime YAML settings
- scripts/ entry points for history, backtest, and paper scanner
- scanner/ package modules
- data/ raw and processed datasets
- tests/ unit tests
