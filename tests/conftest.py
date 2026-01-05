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
    """Create and configure a test application instance.

    Creates a Flask application configured for testing with the frontend
    static folder as the static directory.

    Yields:
        Flask: A configured Flask application instance in testing mode.
    """
    # Use a test static folder
    test_static = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "src", "frontend"
    )
    app = create_app(static_folder=test_static, testing=True)
    yield app


@pytest.fixture
def client(app):
    """Create a test client for the application.

    Args:
        app: The Flask application fixture.

    Returns:
        FlaskClient: A test client for making HTTP requests to the application.
    """
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a test CLI runner for the application.

    Args:
        app: The Flask application fixture.

    Returns:
        FlaskCliRunner: A CLI runner for testing Flask CLI commands.
    """
    return app.test_cli_runner()


@pytest.fixture
def content_generator():
    """Create a ContentGenerator instance for testing.

    Returns:
        ContentGenerator: A content generator initialized with a fixed test seed
            for reproducible test results.
    """
    return ContentGenerator(seed="test-seed")


@pytest.fixture
def sample_level_content():
    """Create sample level content for testing.

    Returns:
        LevelContent: A pre-configured level content object representing
            depth 0 (The Surface) with a sequence puzzle for testing.
    """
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
    """Provide a list of depth values for parameterized testing.

    Returns:
        list[int]: A list of integers from 0 to 14 representing different
            depth levels to test.
    """
    return list(range(0, 15))
