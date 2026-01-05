"""
Unit tests for the ContentGenerator class.
"""

import pytest
from src.backend.server import ContentGenerator, LevelContent


class TestContentGenerator:
    """Test suite for ContentGenerator."""
    
    def test_init_default_seed(self):
        """Test ContentGenerator initialization with default seed.

        Verifies that a ContentGenerator created without arguments
        uses the expected default seed value.
        """
        generator = ContentGenerator()
        assert generator.seed == "recursive-web"
    
    def test_init_custom_seed(self):
        """Test ContentGenerator initialization with custom seed.

        Verifies that a ContentGenerator created with a custom seed
        stores that seed correctly.
        """
        generator = ContentGenerator(seed="custom-seed")
        assert generator.seed == "custom-seed"
    
    def test_get_theme_valid_depths(self, content_generator):
        """Test theme retrieval for valid depth values.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that themes can be retrieved for depths 0-19 and contain
        the required title and description fields as strings.
        """
        for depth in range(20):
            theme = content_generator.get_theme(depth)
            assert "title" in theme
            assert "description" in theme
            assert isinstance(theme["title"], str)
            assert isinstance(theme["description"], str)
    
    def test_get_theme_cycles(self, content_generator):
        """Test that themes cycle correctly.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that themes wrap around after reaching the maximum theme index,
        so depth 0 and depth 10 return the same theme.
        """
        theme_0 = content_generator.get_theme(0)
        theme_10 = content_generator.get_theme(10)
        assert theme_0 == theme_10
    
    def test_get_theme_returns_copy(self, content_generator):
        """Test that get_theme returns a copy, not the original.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that modifying a returned theme dictionary does not
        affect subsequently retrieved themes.
        """
        theme1 = content_generator.get_theme(0)
        theme2 = content_generator.get_theme(0)
        theme1["title"] = "Modified"
        assert theme2["title"] != "Modified"
    
    def test_get_color_valid_depths(self, content_generator):
        """Test color retrieval for valid depth values.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that colors can be retrieved for depths 0-19 and are
        valid hex color codes (e.g., #ffffff).
        """
        for depth in range(20):
            color = content_generator.get_color(depth)
            assert color.startswith("#")
            assert len(color) == 7
    
    def test_get_color_cycles(self, content_generator):
        """Test that colors cycle correctly.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that colors wrap around after reaching the maximum color index,
        so depth 0 and depth 10 return the same color.
        """
        color_0 = content_generator.get_color(0)
        color_10 = content_generator.get_color(10)
        assert color_0 == color_10
    
    def test_generate_puzzle_structure(self, content_generator):
        """Test puzzle generation structure.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that generated puzzles contain all required fields
        (type, size, sequence, solved) and that solved defaults to False.
        """
        for depth in range(10):
            puzzle = content_generator.generate_puzzle(depth)
            assert "type" in puzzle
            assert "size" in puzzle
            assert "sequence" in puzzle
            assert "solved" in puzzle
            assert puzzle["solved"] is False
    
    def test_generate_puzzle_types(self, content_generator):
        """Test puzzle type assignment.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that all expected puzzle types (sequence, pattern, memory)
        are generated across different depths.
        """
        types_seen = set()
        for depth in range(10):
            puzzle = content_generator.generate_puzzle(depth)
            types_seen.add(puzzle["type"])
        
        assert "sequence" in types_seen
        assert "pattern" in types_seen
        assert "memory" in types_seen
    
    def test_generate_puzzle_size_increases(self, content_generator):
        """Test that puzzle size increases with depth.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that puzzles at higher depths have sizes greater than
        or equal to puzzles at lower depths.
        """
        size_0 = content_generator.generate_puzzle(0)["size"]
        size_10 = content_generator.generate_puzzle(10)["size"]
        assert size_10 >= size_0
    
    def test_generate_puzzle_size_capped(self, content_generator):
        """Test that puzzle size is capped at maximum.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that puzzle size does not exceed the maximum of 9,
        even at very high depths.
        """
        puzzle = content_generator.generate_puzzle(100)
        assert puzzle["size"] <= 9
    
    def test_generate_puzzle_sequence_length(self, content_generator):
        """Test that sequence length matches size.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that the sequence array length equals the puzzle size.
        """
        for depth in range(10):
            puzzle = content_generator.generate_puzzle(depth)
            assert len(puzzle["sequence"]) == puzzle["size"]
    
    def test_generate_level_returns_level_content(self, content_generator):
        """Test that generate_level returns LevelContent instance.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that generate_level returns a LevelContent dataclass instance.
        """
        level = content_generator.generate_level(0)
        assert isinstance(level, LevelContent)
    
    def test_generate_level_all_fields(self, content_generator):
        """Test that all LevelContent fields are populated.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that all fields of the generated LevelContent are
        populated with non-None values.
        """
        level = content_generator.generate_level(5)
        assert level.depth == 5
        assert level.title is not None
        assert level.description is not None
        assert level.message is not None
        assert level.color is not None
        assert level.puzzle is not None
    
    def test_generate_level_message_format(self, content_generator):
        """Test level message format.

        Args:
            content_generator: Pytest fixture providing a ContentGenerator instance.

        Verifies that the level message follows the expected format
        including the depth number and title.
        """
        level = content_generator.generate_level(3)
        assert level.message.startswith("Level 3:")
        assert level.title in level.message
    
    def test_deterministic_generation(self):
        """Test that same seed produces same results.

        Verifies that two ContentGenerator instances with the same seed
        produce identical level content for all depths.
        """
        gen1 = ContentGenerator(seed="test")
        gen2 = ContentGenerator(seed="test")
        
        for depth in range(10):
            level1 = gen1.generate_level(depth)
            level2 = gen2.generate_level(depth)
            assert level1.title == level2.title
            assert level1.color == level2.color
    
    def test_different_seeds_different_hash(self):
        """Test that different seeds produce different hash values.

        Verifies that ContentGenerator instances with different seeds
        produce different deterministic values for the same depth.
        """
        gen1 = ContentGenerator(seed="seed1")
        gen2 = ContentGenerator(seed="seed2")
        
        val1 = gen1._get_deterministic_value(0)
        val2 = gen2._get_deterministic_value(0)
        assert val1 != val2
    
    def test_themes_list_populated(self):
        """Test that THEMES class variable is populated.

        Verifies that the THEMES class variable contains at least one theme
        and that each theme has the required title and description fields.
        """
        assert len(ContentGenerator.THEMES) > 0
        for theme in ContentGenerator.THEMES:
            assert "title" in theme
            assert "description" in theme
    
    def test_colors_list_populated(self):
        """Test that COLORS class variable is populated.

        Verifies that the COLORS class variable contains exactly 10 colors
        and that each color is a valid hex color code.
        """
        assert len(ContentGenerator.COLORS) == 10
        for color in ContentGenerator.COLORS:
            assert color.startswith("#")
    
    def test_puzzle_types_list_populated(self):
        """Test that PUZZLE_TYPES class variable is populated.

        Verifies that the PUZZLE_TYPES class variable contains exactly 3 types.
        """
        assert len(ContentGenerator.PUZZLE_TYPES) == 3


class TestLevelContent:
    """Test suite for LevelContent dataclass."""
    
    def test_create_level_content(self):
        """Test creating LevelContent instance.

        Verifies that a LevelContent dataclass can be instantiated
        with all required fields and stores values correctly.
        """
        content = LevelContent(
            depth=1,
            title="Test",
            description="Test description",
            message="Test message",
            color="#ffffff",
            puzzle={"type": "test", "solved": False}
        )
        assert content.depth == 1
        assert content.title == "Test"
    
    def test_level_content_equality(self):
        """Test LevelContent equality comparison.

        Verifies that two LevelContent instances with identical field values
        are considered equal.
        """
        content1 = LevelContent(
            depth=1,
            title="Test",
            description="Desc",
            message="Msg",
            color="#fff",
            puzzle={}
        )
        content2 = LevelContent(
            depth=1,
            title="Test",
            description="Desc",
            message="Msg",
            color="#fff",
            puzzle={}
        )
        assert content1 == content2
    
    def test_level_content_inequality(self):
        """Test LevelContent inequality comparison.

        Verifies that two LevelContent instances with different field values
        are not considered equal.
        """
        content1 = LevelContent(
            depth=1,
            title="Test1",
            description="Desc",
            message="Msg",
            color="#fff",
            puzzle={}
        )
        content2 = LevelContent(
            depth=2,
            title="Test2",
            description="Desc",
            message="Msg",
            color="#fff",
            puzzle={}
        )
        assert content1 != content2
