# Boxer - Copilot Workspace Instructions

## Project Overview
- **Type**: Python Flask web application
- **Purpose**: Generic scaffold for building tool-based web apps with a sidebar, header, and working area
- **Entry point**: `run.py` (runs dev server on localhost:5000)

## Conventions
- Flask app factory pattern in `app/__init__.py`
- Blueprints in `app/routes/`
- Jinja2 templates extend `base.html`
- Dark theme with CSS custom properties in `main.css`
- Vanilla JS (no frameworks), each feature in its own IIFE module
- Page-specific scripts use `{% block scripts %}` rather than global includes

## Development
- Activate venv before running: `venv\Scripts\activate`
- Install deps: `pip install -r requirements.txt`
- Run dev server: `python run.py`
