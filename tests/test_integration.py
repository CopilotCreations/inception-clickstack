"""
Integration tests for the Recursive Web application.
"""

import pytest
import json
from src.backend.server import create_app, ContentGenerator


class TestEndToEndFlow:
    """Integration tests for complete user flows."""
    
    def test_navigate_through_levels(self, client):
        """Test navigating through multiple levels.

        Verifies that the application correctly handles navigation through
        10 consecutive depth levels and returns valid data for each.

        Args:
            client: Flask test client fixture.
        """
        depths_visited = []
        
        for depth in range(10):
            response = client.get(f"/api/level/{depth}")
            assert response.status_code == 200
            
            data = json.loads(response.data)
            assert data["depth"] == depth
            depths_visited.append(depth)
        
        assert len(depths_visited) == 10
    
    def test_levels_have_unique_themes(self, client):
        """Test that levels cycle through themes.

        Verifies that each of the first 10 levels has a unique theme title,
        ensuring theme variety across different depth levels.

        Args:
            client: Flask test client fixture.
        """
        themes_seen = set()
        
        for depth in range(10):
            response = client.get(f"/api/level/{depth}")
            data = json.loads(response.data)
            themes_seen.add(data["title"])
        
        # Should see multiple unique themes
        assert len(themes_seen) == 10
    
    def test_batch_level_loading(self, client):
        """Test loading multiple levels at once.

        Verifies that the batch levels endpoint correctly returns multiple
        levels in a single request with proper depth ordering.

        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?start=0&count=10")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        levels = data["levels"]
        
        assert len(levels) == 10
        for i, level in enumerate(levels):
            assert level["depth"] == i
    
    def test_puzzle_progression(self, client):
        """Test puzzle complexity increases with depth.

        Verifies that puzzle sizes increase or stay the same as depth
        increases, ensuring proper difficulty progression.

        Args:
            client: Flask test client fixture.
        """
        sizes = []
        
        for depth in [0, 5, 10, 15]:
            response = client.get(f"/api/level/{depth}")
            data = json.loads(response.data)
            sizes.append(data["puzzle"]["size"])
        
        # Later levels should have larger or equal puzzle sizes
        for i in range(len(sizes) - 1):
            assert sizes[i] <= sizes[i + 1]
    
    def test_color_cycling(self, client):
        """Test that colors cycle through the palette.

        Verifies that the first 10 levels each have a unique color,
        demonstrating proper color cycling through the palette.

        Args:
            client: Flask test client fixture.
        """
        colors = []
        
        for depth in range(10):
            response = client.get(f"/api/level/{depth}")
            data = json.loads(response.data)
            colors.append(data["color"])
        
        # All 10 colors should be different
        assert len(set(colors)) == 10


class TestContentConsistency:
    """Test content generation consistency."""
    
    def test_same_depth_same_content(self, client):
        """Test that same depth always returns same content.

        Verifies content generation is deterministic by requesting the
        same depth twice and comparing title, description, and color.

        Args:
            client: Flask test client fixture.
        """
        response1 = client.get("/api/level/5")
        response2 = client.get("/api/level/5")
        
        data1 = json.loads(response1.data)
        data2 = json.loads(response2.data)
        
        assert data1["title"] == data2["title"]
        assert data1["description"] == data2["description"]
        assert data1["color"] == data2["color"]
    
    def test_puzzle_sequences_deterministic(self, client):
        """Test that puzzle sequences are deterministic.

        Verifies that puzzle sequences for a given depth are consistent
        across multiple requests.

        Args:
            client: Flask test client fixture.
        """
        response1 = client.get("/api/level/7")
        response2 = client.get("/api/level/7")
        
        data1 = json.loads(response1.data)
        data2 = json.loads(response2.data)
        
        assert data1["puzzle"]["sequence"] == data2["puzzle"]["sequence"]


class TestBoundaryConditions:
    """Test boundary and edge cases."""
    
    def test_depth_zero(self, client):
        """Test depth zero is valid.

        Verifies that depth zero is accepted as a valid level and returns
        the expected data structure.

        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/0")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data["depth"] == 0
    
    def test_maximum_depth(self, client, app):
        """Test maximum depth is valid.

        Verifies that requests at the configured maximum depth are accepted.

        Args:
            client: Flask test client fixture.
            app: Flask application fixture with configuration.
        """
        max_depth = app.config["MAX_DEPTH"]
        response = client.get(f"/api/level/{max_depth}")
        assert response.status_code == 200
    
    def test_just_beyond_max_depth(self, client, app):
        """Test just beyond max depth is invalid.

        Verifies that requests one level beyond the maximum depth are
        rejected with a 400 status code.

        Args:
            client: Flask test client fixture.
            app: Flask application fixture with configuration.
        """
        max_depth = app.config["MAX_DEPTH"]
        response = client.get(f"/api/level/{max_depth + 1}")
        assert response.status_code == 400
    
    def test_very_large_depth(self, client):
        """Test very large depth is handled.

        Verifies that extremely large depth values are properly rejected
        with a 400 status code.

        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/level/999999")
        assert response.status_code == 400


class TestApplicationState:
    """Test application state and configuration."""
    
    def test_config_matches_behavior(self, client):
        """Test that config endpoint matches actual behavior.

        Verifies that the max_depth value from the config endpoint accurately
        reflects the actual depth limits enforced by the level endpoints.

        Args:
            client: Flask test client fixture.
        """
        config_response = client.get("/api/config")
        config = json.loads(config_response.data)
        
        # Max depth from config should match actual limits
        max_depth = config["max_depth"]
        
        # Should work at max
        response = client.get(f"/api/level/{max_depth}")
        assert response.status_code == 200
        
        # Should fail beyond max
        response = client.get(f"/api/level/{max_depth + 1}")
        assert response.status_code == 400
    
    def test_themes_count_matches(self, client):
        """Test themes count in config matches available themes.

        Verifies that the themes_count value in the config endpoint matches
        the actual number of themes defined in ContentGenerator.

        Args:
            client: Flask test client fixture.
        """
        config_response = client.get("/api/config")
        config = json.loads(config_response.data)
        
        themes_count = config["themes_count"]
        assert themes_count == len(ContentGenerator.THEMES)
    
    def test_puzzle_types_match(self, client):
        """Test puzzle types in config match available types.

        Verifies that the puzzle_types list in the config endpoint matches
        the actual puzzle types defined in ContentGenerator.

        Args:
            client: Flask test client fixture.
        """
        config_response = client.get("/api/config")
        config = json.loads(config_response.data)
        
        puzzle_types = config["puzzle_types"]
        assert puzzle_types == ContentGenerator.PUZZLE_TYPES


class TestPerformance:
    """Test performance-related aspects."""
    
    def test_multiple_rapid_requests(self, client):
        """Test handling multiple rapid requests.

        Verifies that the application can handle 50 rapid consecutive
        requests without failures.

        Args:
            client: Flask test client fixture.
        """
        for _ in range(50):
            response = client.get("/api/level/0")
            assert response.status_code == 200
    
    def test_large_batch_request(self, client):
        """Test requesting maximum batch size.

        Verifies that a batch request for 20 levels returns the expected
        number of level objects.

        Args:
            client: Flask test client fixture.
        """
        response = client.get("/api/levels?count=20")
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data["levels"]) == 20


class TestDataIntegrity:
    """Test data integrity and validation."""
    
    def test_puzzle_sequence_values_valid(self, client):
        """Test puzzle sequence values are within range.

        Verifies that all puzzle sequence values across the first 20 levels
        are within the valid range of 0-9.

        Args:
            client: Flask test client fixture.
        """
        for depth in range(20):
            response = client.get(f"/api/level/{depth}")
            data = json.loads(response.data)
            
            for value in data["puzzle"]["sequence"]:
                assert 0 <= value <= 9
    
    def test_color_format_valid(self, client):
        """Test color format is valid hex.

        Verifies that all color values are valid 7-character hex color codes
        (e.g., #RRGGBB format).

        Args:
            client: Flask test client fixture.
        """
        for depth in range(10):
            response = client.get(f"/api/level/{depth}")
            data = json.loads(response.data)
            
            color = data["color"]
            assert color.startswith("#")
            assert len(color) == 7
            # Check it's valid hex
            int(color[1:], 16)
    
    def test_puzzle_size_matches_sequence_length(self, client):
        """Test puzzle size matches sequence length.

        Verifies that the reported puzzle size matches the actual length
        of the puzzle sequence for the first 15 levels.

        Args:
            client: Flask test client fixture.
        """
        for depth in range(15):
            response = client.get(f"/api/level/{depth}")
            data = json.loads(response.data)
            puzzle = data["puzzle"]
            
            assert puzzle["size"] == len(puzzle["sequence"])
