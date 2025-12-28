# Recursive Web - User Guide

## Introduction

Recursive Web is an interactive visual experience where web pages contain smaller versions of themselves, creating an infinite recursive effect. Dive deeper into the frames to explore procedurally generated content, solve puzzles, and experience a mind-bending journey through nested realities.

## Quick Start

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Installation

1. **Clone or download the project**
   ```bash
   cd inception-clickstack
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python run.py
   ```

4. **Open in browser**
   Navigate to `http://localhost:5000`

## Using the Application

### Main Interface

```
┌─────────────────────────────────────────────────────────────┐
│  Recursive Web                           Depth: 0 / 10      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────┐  ┌─────────────────────────────┐  │
│  │                     │  │                             │  │
│  │    Level Content    │  │     ┌─────────────────┐    │  │
│  │    & Description    │  │     │   Nested Frame  │    │  │
│  │                     │  │     │    (Click to    │    │  │
│  │  ┌───────────────┐  │  │     │    dive deeper) │    │  │
│  │  │ Puzzle Area   │  │  │     └─────────────────┘    │  │
│  │  └───────────────┘  │  │                             │  │
│  └─────────────────────┘  └─────────────────────────────┘  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│  [← Back]  [Reset]                         Max Depth: [10]  │
└─────────────────────────────────────────────────────────────┘
```

### Navigation

#### Diving Deeper
- **Click** the recursive frame on the right to go deeper
- **Keyboard**: Press `↓` or `→` arrow keys
- **Enter/Space**: When frame is focused

#### Going Back
- **Click** the "← Back" button
- **Keyboard**: Press `↑` or `←` arrow keys

#### Reset
- **Click** the "Reset" button
- **Keyboard**: Press `Escape`

### Level Content

Each level features:
- **Title**: Thematic name for the level
- **Description**: Atmospheric text describing the level
- **Puzzle**: Interactive challenge unique to each level
- **Visual Theme**: Color-coded border and effects

### Puzzles

Puzzles appear in the puzzle area on the left. The current puzzle types include:

1. **Sequence**: Click numbered pieces in the correct order
2. **Pattern**: Match repeating patterns
3. **Memory**: Remember and repeat sequences

Puzzle complexity increases as you go deeper.

### Adjusting Settings

**Max Depth**: Use the number input in the footer to set maximum recursion depth (1-20)

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↓` or `→` | Dive deeper |
| `↑` or `←` | Go back |
| `Escape` | Reset to level 0 |
| `Tab` | Focus frame |
| `Enter` / `Space` | Activate focused element |

## Command Line Options

```bash
python run.py [OPTIONS]
```

| Option | Default | Description |
|--------|---------|-------------|
| `--host` | `0.0.0.0` | Host to bind to |
| `--port` | `5000` | Port to listen on |
| `--debug` | `false` | Enable debug mode |
| `--version` | - | Show version information |
| `--help` | - | Show help message |

### Examples

```bash
# Start on default port 5000
python run.py

# Start on port 8080
python run.py --port 8080

# Start with debug mode (auto-reload on changes)
python run.py --debug

# Bind to localhost only
python run.py --host 127.0.0.1

# Combine options
python run.py --host 127.0.0.1 --port 3000 --debug
```

## Environment Variables

Create a `.env` file (copy from `.env.example`) to configure:

```bash
# Server settings
HOST=0.0.0.0
PORT=5000
DEBUG=false

# Application settings
MAX_DEPTH=100
```

## API Reference

The backend exposes a REST API for programmatic access:

### Get Level Content
```
GET /api/level/{depth}
```

**Parameters:**
- `depth` (integer): The recursion level (0 to MAX_DEPTH)

**Response:**
```json
{
  "depth": 0,
  "title": "The Surface",
  "description": "Where reality meets perception.",
  "message": "Level 0: The Surface",
  "color": "#6366f1",
  "puzzle": {
    "type": "sequence",
    "size": 3,
    "sequence": [0, 1, 2],
    "solved": false
  }
}
```

### Get Multiple Levels
```
GET /api/levels?start={start}&count={count}
```

**Parameters:**
- `start` (integer, optional): Starting depth (default: 0)
- `count` (integer, optional): Number of levels (default: 5, max: 20)

**Response:**
```json
{
  "levels": [...],
  "start": 0,
  "count": 5,
  "max_depth": 100
}
```

### Get Configuration
```
GET /api/config
```

**Response:**
```json
{
  "max_depth": 100,
  "version": "1.0.0",
  "themes_count": 10,
  "puzzle_types": ["sequence", "pattern", "memory"]
}
```

### Health Check
```
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "recursive-web"
}
```

## Running Tests

### Run All Tests
```bash
pytest tests/ -v
```

### Run with Coverage Report
```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

### Run Specific Test File
```bash
pytest tests/test_content_generator.py -v
```

### Run Specific Test
```bash
pytest tests/test_server.py::TestLevelAPI::test_get_level_zero -v
```

## Troubleshooting

### Application Won't Start

**Port already in use:**
```bash
# Change the port
python run.py --port 8080
```

**Missing dependencies:**
```bash
pip install -r requirements.txt
```

### Can't Access from Network

**Bind to all interfaces:**
```bash
python run.py --host 0.0.0.0
```

**Check firewall** - ensure port 5000 is allowed.

### Slow Performance

- Reduce max depth setting
- Use a modern browser
- Close other resource-intensive applications

### Frame Not Rendering

- Check browser console for JavaScript errors
- Ensure JavaScript is enabled
- Try clearing browser cache

## Browser Support

| Browser | Minimum Version |
|---------|-----------------|
| Chrome | 80+ |
| Firefox | 75+ |
| Safari | 13+ |
| Edge | 80+ |

## Production Deployment

### Using Gunicorn (Linux/macOS)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "src.backend.server:create_app()"
```

### Using Waitress (Windows)
```bash
pip install waitress
waitress-serve --port=5000 "src.backend.server:create_app()"
```

### Reverse Proxy (Nginx)
```nginx
server {
    listen 80;
    server_name example.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /static {
        alias /path/to/src/frontend;
        expires 1d;
    }
}
```

## Getting Help

- Check the [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- Review [SUGGESTIONS.md](SUGGESTIONS.md) for known limitations and ideas
- Open an issue on the repository for bugs or feature requests
