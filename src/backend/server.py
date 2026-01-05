"""
Recursive Web - Backend Server Module

A Flask-based server that serves the recursive web application,
generates procedural content, and manages level data.
"""

import os
import json
import hashlib
from typing import Optional
from flask import Flask, send_from_directory, jsonify, request
from dataclasses import dataclass, asdict


@dataclass
class LevelContent:
    """Data class representing content for a recursion level."""
    depth: int
    title: str
    description: str
    message: str
    color: str
    puzzle: dict


class ContentGenerator:
    """Generates procedural content for each recursion level."""
    
    THEMES = [
        {"title": "The Surface", "description": "Where reality meets perception."},
        {"title": "First Descent", "description": "Patterns begin to emerge."},
        {"title": "The Echo Chamber", "description": "Reflections of reflections."},
        {"title": "Fractal Dreams", "description": "Self-similarity in infinite forms."},
        {"title": "The Void Between", "description": "Space folds upon itself."},
        {"title": "Quantum Layers", "description": "Observation changes everything."},
        {"title": "The Mirror World", "description": "What you see is what you are."},
        {"title": "Infinity's Edge", "description": "Where endings become beginnings."},
        {"title": "The Core", "description": "The heart of recursion pulses here."},
        {"title": "Beyond the Limit", "description": "You've gone further than most."},
    ]
    
    COLORS = [
        "#6366f1", "#8b5cf6", "#a855f7", "#d946ef", "#ec4899",
        "#f43f5e", "#ef4444", "#f97316", "#eab308", "#22c55e"
    ]
    
    PUZZLE_TYPES = ["sequence", "pattern", "memory"]
    
    def __init__(self, seed: Optional[str] = None):
        """Initialize the content generator with an optional seed.
        
        Args:
            seed: Optional seed string for deterministic content generation.
                Defaults to "recursive-web" if not provided.
        """
        self.seed = seed or "recursive-web"
    
    def _get_deterministic_value(self, depth: int, variant: str = "") -> int:
        """Generate a deterministic value based on depth and seed.
        
        Args:
            depth: The recursion depth level.
            variant: Optional variant string for additional randomization.
        
        Returns:
            An integer derived from the MD5 hash of the combined inputs.
        """
        hash_input = f"{self.seed}-{depth}-{variant}"
        hash_value = hashlib.md5(hash_input.encode()).hexdigest()
        return int(hash_value[:8], 16)
    
    def get_theme(self, depth: int) -> dict:
        """Get the theme for a specific depth level.
        
        Args:
            depth: The recursion depth level.
        
        Returns:
            A dictionary containing 'title' and 'description' for the theme.
        """
        index = depth % len(self.THEMES)
        return self.THEMES[index].copy()
    
    def get_color(self, depth: int) -> str:
        """Get the color for a specific depth level.
        
        Args:
            depth: The recursion depth level.
        
        Returns:
            A hex color string (e.g., "#6366f1") for the level.
        """
        index = depth % len(self.COLORS)
        return self.COLORS[index]
    
    def generate_puzzle(self, depth: int) -> dict:
        """Generate a puzzle configuration for the given depth.
        
        Args:
            depth: The recursion depth level.
        
        Returns:
            A dictionary containing puzzle configuration with keys:
                - type: The puzzle type (sequence, pattern, or memory).
                - size: The puzzle size (3-9 based on depth).
                - sequence: A list of integer values for the puzzle.
                - solved: Boolean indicating if the puzzle is solved.
        """
        puzzle_type = self.PUZZLE_TYPES[depth % len(self.PUZZLE_TYPES)]
        size = min(3 + depth // 2, 9)
        
        sequence = []
        for i in range(size):
            value = (depth + i * (depth + 1)) % 10
            sequence.append(value)
        
        return {
            "type": puzzle_type,
            "size": size,
            "sequence": sequence,
            "solved": False
        }
    
    def generate_level(self, depth: int) -> LevelContent:
        """Generate complete content for a recursion level.
        
        Args:
            depth: The recursion depth level.
        
        Returns:
            A LevelContent dataclass instance containing all level data
            including theme, color, and puzzle configuration.
        """
        theme = self.get_theme(depth)
        color = self.get_color(depth)
        puzzle = self.generate_puzzle(depth)
        
        return LevelContent(
            depth=depth,
            title=theme["title"],
            description=theme["description"],
            message=f"Level {depth}: {theme['title']}",
            color=color,
            puzzle=puzzle
        )


def create_app(static_folder: Optional[str] = None, testing: bool = False) -> Flask:
    """
    Create and configure the Flask application.
    
    Args:
        static_folder: Path to static files directory
        testing: Enable testing mode
        
    Returns:
        Configured Flask application
    """
    # Determine paths
    if static_folder is None:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        static_folder = os.path.join(current_dir, "..", "frontend")
    
    app = Flask(__name__, static_folder=static_folder)
    app.config["TESTING"] = testing
    
    # Initialize content generator
    content_generator = ContentGenerator()
    
    # Store app configuration
    app.config["MAX_DEPTH"] = int(os.environ.get("MAX_DEPTH", 100))
    app.config["CONTENT_GENERATOR"] = content_generator
    
    @app.route("/")
    def index():
        """Serve the main HTML page.
        
        Returns:
            The index.html file from the static folder.
        """
        return send_from_directory(app.static_folder, "index.html")
    
    @app.route("/static/<path:filename>")
    def static_files(filename):
        """Serve static files (CSS, JS).
        
        Args:
            filename: The path to the static file to serve.
        
        Returns:
            The requested static file from the static folder.
        """
        return send_from_directory(app.static_folder, filename)
    
    @app.route("/api/level/<int:depth>")
    def get_level(depth: int):
        """
        Get content for a specific recursion level.
        
        Args:
            depth: The depth level to retrieve content for
            
        Returns:
            JSON response with level content
        """
        max_depth = app.config["MAX_DEPTH"]
        
        if depth < 0:
            return jsonify({"error": "Depth must be non-negative"}), 400
        
        if depth > max_depth:
            return jsonify({"error": f"Depth exceeds maximum ({max_depth})"}), 400
        
        generator = app.config["CONTENT_GENERATOR"]
        level_content = generator.generate_level(depth)
        
        return jsonify(asdict(level_content))
    
    @app.route("/api/levels")
    def get_levels():
        """
        Get content for multiple levels at once.
        
        Query params:
            start: Starting depth (default: 0)
            count: Number of levels to retrieve (default: 5, max: 20)
            
        Returns:
            JSON response with array of level content
        """
        start = request.args.get("start", 0, type=int)
        count = request.args.get("count", 5, type=int)
        
        # Validate parameters
        start = max(0, start)
        count = min(max(1, count), 20)
        max_depth = app.config["MAX_DEPTH"]
        
        generator = app.config["CONTENT_GENERATOR"]
        levels = []
        
        for depth in range(start, min(start + count, max_depth + 1)):
            level_content = generator.generate_level(depth)
            levels.append(asdict(level_content))
        
        return jsonify({
            "levels": levels,
            "start": start,
            "count": len(levels),
            "max_depth": max_depth
        })
    
    @app.route("/api/config")
    def get_config():
        """Get application configuration.
        
        Returns:
            JSON response containing max_depth, version, themes_count,
            and available puzzle_types.
        """
        return jsonify({
            "max_depth": app.config["MAX_DEPTH"],
            "version": "1.0.0",
            "themes_count": len(ContentGenerator.THEMES),
            "puzzle_types": ContentGenerator.PUZZLE_TYPES
        })
    
    @app.route("/api/health")
    def health_check():
        """Health check endpoint.
        
        Returns:
            JSON response with status and service name for health monitoring.
        """
        return jsonify({
            "status": "healthy",
            "service": "recursive-web"
        })
    
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors.
        
        Args:
            error: The error object from Flask.
        
        Returns:
            JSON response with error message and 404 status code.
        """
        return jsonify({"error": "Not found"}), 404
    
    @app.errorhandler(500)
    def server_error(error):
        """Handle 500 errors.
        
        Args:
            error: The error object from Flask.
        
        Returns:
            JSON response with error message and 500 status code.
        """
        return jsonify({"error": "Internal server error"}), 500
    
    return app


def run_server(host: str = "0.0.0.0", port: int = 5000, debug: bool = False):
    """
    Run the Flask development server.
    
    Args:
        host: Host to bind to
        port: Port to listen on
        debug: Enable debug mode
    """
    app = create_app()
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Recursive Web Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=5000, help="Port to listen on")
    parser.add_argument("--debug", action="store_true", help="Enable debug mode")
    
    args = parser.parse_args()
    run_server(host=args.host, port=args.port, debug=args.debug)
