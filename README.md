# Inventory Management API (Flask)

Simple Flask REST API for managing an inventory with external API integration (OpenFoodFacts).

Quick start

1. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Run the app

```bash
python run.py
```

3. Use the CLI (in another shell)

```bash
python cli.py list-items
python cli.py add --name "Banana" --quantity 5
python cli.py fetch 1234567890123
```

4. Run tests

```bash
pytest -q
```

Files of interest

- `app/routes.py`: API routes and external API integration
- `app/models.py`: in-memory inventory model
- `cli.py`: small CLI client to exercise the API
- `tests/test_api.py`: pytest tests
