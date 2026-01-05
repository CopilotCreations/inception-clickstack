"""
Unit tests for the Flask server routes and API endpoints.
"""

import pytest
import json
from src.backend.server import create_app


class TestServerRoutes:
    """Test suite for server routes."""
    
    def test_index_route(self, client):
        """Test the index route returns HTML.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/")
        assert response.status_code == 200
        assert b"<!DOCTYPE html>" in response.data or b"Recursive Web" in response.data
    
    def test_static_css_route(self, client):
        """Test serving static CSS file.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/static/style.css")
        assert response.status_code == 200
        assert b"recursive" in response.data.lower() or b"css" in response.data.lower()
    
    def test_static_js_route(self, client):
        """Test serving static JavaScript file.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/static/main.js")
        assert response.status_code == 200
        assert b"RecursiveWeb" in response.data
    
    def test_static_nonexistent_file(self, client):
        """Test 404 for non-existent static file.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/static/nonexistent.xyz")
        assert response.status_code == 404


class TestLevelAPI:
    """Test suite for level API endpoints."""
    
    def test_get_level_zero(self, client):
        """Test getting level 0 content.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/0")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data["depth"] == 0
        assert "title" in data
        assert "description" in data
        assert "puzzle" in data
    
    def test_get_level_various_depths(self, client):
        """Test getting content for various depths.
        
        Args:
            client: Flask test client fixture.
        """
        for depth in [0, 1, 5, 10, 50]:
            response = client.get(f"/api/level/{depth}")
            assert response.status_code == 200
            
            data = json.loads(response.data)
            assert data["depth"] == depth
    
    def test_get_level_negative_depth(self, client):
        """Test error for negative depth.
        
        Flask's int converter doesn't match negative values, returns 404.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/-1")
        # Flask's int converter doesn't match negative values, returns 404
        assert response.status_code == 404
    
    def test_get_level_exceeds_max(self, client, app):
        """Test error when depth exceeds maximum.
        
        Args:
            client: Flask test client fixture.
            app: Flask application fixture.
        """
        max_depth = app.config["MAX_DEPTH"]
        response = client.get(f"/api/level/{max_depth + 1}")
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert "error" in data
    
    def test_level_content_structure(self, client):
        """Test that level content has correct structure.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/5")
        data = json.loads(response.data)
        
        required_fields = ["depth", "title", "description", "message", "color", "puzzle"]
        for field in required_fields:
            assert field in data, f"Missing field: {field}"
    
    def test_level_puzzle_structure(self, client):
        """Test that puzzle has correct structure.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/3")
        data = json.loads(response.data)
        puzzle = data["puzzle"]
        
        assert "type" in puzzle
        assert "size" in puzzle
        assert "sequence" in puzzle
        assert "solved" in puzzle


class TestLevelsAPI:
    """Test suite for multiple levels API endpoint."""
    
    def test_get_levels_default(self, client):
        """Test getting multiple levels with defaults.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert "levels" in data
        assert "start" in data
        assert "count" in data
        assert data["start"] == 0
    
    def test_get_levels_with_start(self, client):
        """Test getting levels with custom start.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?start=5")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data["start"] == 5
        assert data["levels"][0]["depth"] == 5
    
    def test_get_levels_with_count(self, client):
        """Test getting levels with custom count.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?count=10")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data["levels"]) == 10
    
    def test_get_levels_count_capped(self, client):
        """Test that count is capped at maximum.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?count=100")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data["levels"]) <= 20
    
    def test_get_levels_negative_start_normalized(self, client):
        """Test that negative start is normalized to 0.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?start=-5")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data["start"] == 0
    
    def test_get_levels_zero_count_normalized(self, client):
        """Test that zero count is normalized to 1.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?count=0")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data["levels"]) >= 1


class TestConfigAPI:
    """Test suite for configuration API endpoint."""
    
    def test_get_config(self, client):
        """Test getting application configuration.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/config")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert "max_depth" in data
        assert "version" in data
        assert "themes_count" in data
        assert "puzzle_types" in data
    
    def test_config_values(self, client):
        """Test configuration values are reasonable.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/config")
        data = json.loads(response.data)
        
        assert data["max_depth"] > 0
        assert data["themes_count"] > 0
        assert len(data["puzzle_types"]) > 0


class TestHealthAPI:
    """Test suite for health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check endpoint.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/health")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data["status"] == "healthy"
        assert data["service"] == "recursive-web"


class TestErrorHandlers:
    """Test suite for error handlers."""
    
    def test_404_handler(self, client):
        """Test 404 error handler.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/nonexistent/route")
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert "error" in data


class TestAppFactory:
    """Test suite for application factory."""
    
    def test_create_app_default(self):
        """Test creating app with defaults."""
        app = create_app(testing=True)
        assert app is not None
        assert app.config["TESTING"] is True
    
    def test_create_app_custom_static(self, tmp_path):
        """Test creating app with custom static folder.
        
        Args:
            tmp_path: Pytest temporary path fixture.
        """
        # Create a minimal index.html
        index_file = tmp_path / "index.html"
        index_file.write_text("<html><body>Test</body></html>")
        
        app = create_app(static_folder=str(tmp_path), testing=True)
        assert app.static_folder == str(tmp_path)
    
    def test_create_app_has_content_generator(self):
        """Test that app has ContentGenerator configured."""
        app = create_app(testing=True)
        assert "CONTENT_GENERATOR" in app.config
    
    def test_create_app_max_depth_from_env(self, monkeypatch):
        """Test MAX_DEPTH can be set from environment.
        
        Args:
            monkeypatch: Pytest monkeypatch fixture for environment manipulation.
        """
        monkeypatch.setenv("MAX_DEPTH", "50")
        app = create_app(testing=True)
        assert app.config["MAX_DEPTH"] == 50


class TestCORS:
    """Test suite for CORS and security headers."""
    
    def test_api_response_json_content_type(self, client):
        """Test that API responses have correct content type.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/0")
        assert response.content_type == "application/json"
    
    def test_health_response_json_content_type(self, client):
        """Test that health endpoint has correct content type.
        
        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/health")
        assert response.content_type == "application/json"
