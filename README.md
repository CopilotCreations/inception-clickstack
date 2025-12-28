# Recursive Web

An interactive, mind-bending web experience where pages embed smaller versions of themselves infinitely. Dive deeper into nested frames, solve puzzles, and explore procedurally generated content.

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.3+-green.svg)
![Tests](https://img.shields.io/badge/tests-68%20passed-success.svg)
![Coverage](https://img.shields.io/badge/coverage-90%25-brightgreen.svg)

## Features

- **Infinite Recursion**: Visual recursive frames that nest within each other
- **Interactive Puzzles**: Level-specific challenges that increase in complexity
- **Procedural Content**: 10 unique themed levels with cycling content
- **Keyboard Navigation**: Full keyboard support for accessibility
- **Responsive Design**: Works on desktop and mobile devices
- **REST API**: Programmatic access to level content

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python run.py

# Open in browser
# Navigate to http://localhost:5000
```

## Navigation

| Action | Mouse | Keyboard |
|--------|-------|----------|
| Dive deeper | Click frame | ↓ or → |
| Go back | Click "Back" | ↑ or ← |
| Reset | Click "Reset" | Escape |

## Project Structure

```
inception-clickstack/
├── run.py                # Entry point
├── requirements.txt      # Dependencies
├── .github/workflows/    # CI/CD pipeline
├── src/
│   ├── frontend/         # HTML, CSS, JavaScript
│   └── backend/          # Flask server
├── tests/                # Unit & integration tests
└── docs/                 # Documentation
```

## Documentation

- [Architecture Guide](docs/ARCHITECTURE.md) - Technical architecture details
- [Usage Guide](docs/USAGE.md) - Complete user documentation
- [Suggestions](docs/SUGGESTIONS.md) - Future improvement ideas

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=term-missing
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /api/level/{depth}` | Get content for specific depth |
| `GET /api/levels` | Get multiple levels |
| `GET /api/config` | Get configuration |
| `GET /api/health` | Health check |

## License

MIT License
