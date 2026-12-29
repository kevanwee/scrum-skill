# Neighbourhood Tool Library

A simple website where neighbours can see which tools are available, borrow one under their name, and return it.

## Setup

Requires Python 3.10 or later. No other software needed.

```
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 in a browser. The site works from any device on the same network at http://<your-laptop-ip>:5000.

Data is stored in `library.db` in this folder and persists between restarts.

## Test

```
python -m pytest tests/ -v
```
