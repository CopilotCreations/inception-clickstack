# Recursive Web - Architecture Documentation

## Overview

Recursive Web is an interactive web application that creates an infinite recursive visual experience. Pages embed smaller versions of themselves, allowing users to "dive" deeper into nested frames. Each level can contain unique content, puzzles, and visual effects.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           CLIENT BROWSER                             │
├─────────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────────┐ │
│  │  index.html │  │  style.css  │  │          main.js            │ │
│  │             │  │             │  │                             │ │
│  │  Container  │  │  Styling &  │  │  RecursiveWeb Class         │ │
│  │  Structure  │  │  Animations │  │  - State Management         │ │
│  │             │  │             │  │  - Event Handling           │ │
│  └─────────────┘  └─────────────┘  │  - Frame Rendering          │ │
│                                    │  - API Communication        │ │
│                                    └─────────────────────────────┘ │
└───────────────────────────────┬─────────────────────────────────────┘
                                │ HTTP/REST API
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         FLASK SERVER                                 │
├─────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────┐  ┌─────────────────────────────────────┐  │
│  │     server.py       │  │       ContentGenerator              │  │
│  │                     │  │                                     │  │
│  │  Routes:            │  │  - Theme generation                 │  │
│  │  - /                │  │  - Puzzle creation                  │  │
│  │  - /static/*        │  │  - Color assignment                 │  │
│  │  - /api/level/:id   │  │  - Deterministic seeding            │  │
│  │  - /api/levels      │  │                                     │  │
│  │  - /api/config      │  │  Data Classes:                      │  │
│  │  - /api/health      │  │  - LevelContent                     │  │
│  └─────────────────────┘  └─────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
recursive-web/
├── run.py                      # Application entry point
├── requirements.txt            # Python dependencies
├── .env.example                # Environment configuration template
├── .gitignore                  # Git ignore patterns
│
├── .github/
│   └── workflows/
│       └── ci.yml              # CI/CD pipeline configuration
│
├── src/
│   ├── __init__.py             # Source package init
│   ├── frontend/
│   │   ├── index.html          # Main HTML structure
│   │   ├── style.css           # CSS styling and animations
│   │   └── main.js             # JavaScript application logic
│   │
│   └── backend/
│       ├── __init__.py         # Backend package init
│       └── server.py           # Flask server and API
│
├── tests/
│   ├── __init__.py             # Tests package init
│   ├── conftest.py             # Pytest fixtures
│   ├── test_content_generator.py
│   ├── test_server.py
│   └── test_integration.py
│
└── docs/
    ├── ARCHITECTURE.md         # This file
    ├── USAGE.md                # User guide
    └── SUGGESTIONS.md          # Future improvements
```

## Component Details

### Frontend Components

#### index.html
The main HTML document that provides the structural foundation:
- Header with depth indicator
- Main content area with level content and puzzle display
- Recursive frame container for visual recursion
- Footer with navigation controls and settings

#### style.css
Comprehensive CSS styling:
- CSS custom properties (variables) for theming
- Responsive grid layout
- Depth-based color variations (10 color cycle)
- Animations for transitions and notifications
- 3D perspective effects for frames
- Mobile-responsive breakpoints

#### main.js
The `RecursiveWeb` class handles all frontend logic:

```javascript
class RecursiveWeb {
    // Core state
    currentDepth: number       // Current recursion level
    maxDepth: number           // Maximum allowed depth
    history: number[]          // Navigation history stack
    levelData: Map             // Cached level content
    puzzleStates: Map          // Puzzle completion states
    
    // Methods
    init()                     // Initialize application
    bindEvents()               // Set up event listeners
    diveDeeper()               // Navigate deeper
    goBack()                   // Navigate to previous level
    reset()                    // Reset to initial state
    loadLevel(depth)           // Load level content
    generateLevelContent(depth) // Fallback content generation
    renderRecursiveFrames()    // Render nested frames
    updateUI()                 // Update UI elements
}
```

### Backend Components

#### server.py

**Flask Application Factory Pattern:**
```python
def create_app(static_folder=None, testing=False) -> Flask:
    """Creates configured Flask application instance."""
```

**API Endpoints:**

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serve main HTML page |
| `/static/<filename>` | GET | Serve static assets |
| `/api/level/<depth>` | GET | Get content for specific depth |
| `/api/levels` | GET | Get multiple levels (batch) |
| `/api/config` | GET | Get application configuration |
| `/api/health` | GET | Health check endpoint |

#### ContentGenerator

Generates procedural content for each recursion level:

```python
class ContentGenerator:
    THEMES: list[dict]      # 10 themed level configurations
    COLORS: list[str]       # 10 hex color codes
    PUZZLE_TYPES: list[str] # ["sequence", "pattern", "memory"]
    
    def generate_level(depth: int) -> LevelContent
    def generate_puzzle(depth: int) -> dict
    def get_theme(depth: int) -> dict
    def get_color(depth: int) -> str
```

#### LevelContent

Data class for level information:

```python
@dataclass
class LevelContent:
    depth: int          # Recursion level
    title: str          # Level title
    description: str    # Level description
    message: str        # Display message
    color: str          # Hex color code
    puzzle: dict        # Puzzle configuration
```

## Data Flow

### Level Loading Sequence

```
User clicks frame → diveDeeper() → loadLevel(newDepth)
                                         │
                    ┌────────────────────┴────────────────────┐
                    │                                          │
              Cache hit?                                  Cache miss
                    │                                          │
                    ▼                                          ▼
           displayLevelContent()                    fetch('/api/level/{depth}')
                                                              │
                                                              ▼
                                                    ContentGenerator
                                                              │
                                                              ▼
                                                    LevelContent JSON
                                                              │
                                                              ▼
                                                    Cache & Display
```

### Frame Rendering

```
renderRecursiveFrames()
         │
         ▼
Calculate framesToRender = min(maxRenderedFrames, maxDepth - currentDepth)
         │
         ▼
For each frame (0 to framesToRender):
    │
    ├── Calculate scale: scale^nestLevel
    ├── Calculate opacity: 1 - (nestLevel * 0.1)
    ├── Get level content
    └── Create nested DOM element
```

## Performance Considerations

### Client-Side Optimizations
- **Frame Limiting**: Only renders `maxRenderedFrames` (default: 5) nested frames
- **Content Caching**: Level data cached in `levelData` Map
- **Lazy Loading**: Frames beyond viewport are simplified
- **CSS Transforms**: Uses GPU-accelerated transforms for scaling

### Server-Side Optimizations
- **Deterministic Generation**: Content is computed on-demand, not stored
- **Efficient Algorithms**: O(1) theme/color lookup via modulo
- **Stateless Design**: No session state required on server
- **Batch API**: `/api/levels` reduces HTTP requests

## Security Considerations

- **Input Validation**: Depth values validated against bounds
- **XSS Prevention**: Content is generated server-side, not user-provided
- **Rate Limiting**: Consider adding for production (not included)
- **CORS**: Add appropriate headers for cross-origin deployments

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | `0.0.0.0` | Server bind address |
| `PORT` | `5000` | Server port |
| `DEBUG` | `false` | Enable debug mode |
| `MAX_DEPTH` | `100` | Maximum recursion depth |

### Runtime Configuration

The frontend accepts configuration in the `RecursiveWeb` constructor:

```javascript
new RecursiveWeb({
    initialDepth: 0,        // Starting depth
    maxDepth: 10,           // Maximum depth limit
    maxRenderedFrames: 5,   // Performance limit
    scaleRatio: 0.8         // Frame scaling factor
});
```

## Testing Strategy

### Unit Tests
- `test_content_generator.py`: Tests ContentGenerator methods
- `test_server.py`: Tests Flask routes and API endpoints

### Integration Tests
- `test_integration.py`: End-to-end flow testing

### Coverage Target
- Minimum 75% code coverage
- All API endpoints tested
- All ContentGenerator methods tested

## Deployment

### Development
```bash
python run.py --debug
```

### Production (Linux)
```bash
gunicorn -w 4 -b 0.0.0.0:5000 "src.backend.server:create_app()"
```

### Production (Windows)
```bash
waitress-serve --port=5000 "src.backend.server:create_app()"
```

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.9+, Flask 2.3+ |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Testing | pytest, pytest-cov, pytest-flask |
| CI/CD | GitHub Actions |
| WSGI | Gunicorn (Linux), Waitress (Windows) |
