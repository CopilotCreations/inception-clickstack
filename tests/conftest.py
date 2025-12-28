"""
Pytest configuration and fixtures for Recursive Web tests.
"""

import os
import sys
import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.backend.server import create_app, ContentGenerator, LevelContent


@pytest.fixture
def app():
    """Create and configure a test application instance."""
    # Use a test static folder
    test_static = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "src", "frontend"
    )
    app = create_app(static_folder=test_static, testing=True)
    yield app


@pytest.fixture
def client(app):
    """Create a test client for the application."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a test CLI runner for the application."""
    return app.test_cli_runner()


@pytest.fixture
def content_generator():
    """Create a ContentGenerator instance for testing."""
    return ContentGenerator(seed="test-seed")


@pytest.fixture
def sample_level_content():
    """Create sample level content for testing."""
    return LevelContent(
        depth=0,
        title="The Surface",
        description="Where reality meets perception.",
        message="Level 0: The Surface",
        color="#6366f1",
        puzzle={
            "type": "sequence",
            "size": 3,
            "sequence": [0, 1, 2],
            "solved": False
        }
    )


@pytest.fixture
def multiple_depths():
    """Provide a list of depth values for parameterized testing."""
    return list(range(0, 15))
