import pytest
from pathlib import Path

from shadow_agent.patch_engine import (
    PatchEngine,
    Patch,
    Hunk,
    PatchValidationResult,
    DiffPreview,
)


class TestPatchEngine:
    def test_generate_unified_diff(self):
        engine = PatchEngine()
        old = "line1\nline2\nline3\n"
        new = "line1\nline2 modified\nline3\n"

        diff = engine.generate_unified_diff(old, new)

        assert "--- original" in diff
        assert "+++ modified" in diff
        assert "-line2" in diff
        assert "+line2 modified" in diff

    def test_parse_unified_diff(self):
        engine = PatchEngine()
        diff_text = """--- original.txt
+++ modified.txt
@@ -1,3 +1,3 @@
 line1
-line2
+line2 modified
 line3
"""

        patches = engine.parse_unified_diff(diff_text)

        assert len(patches) == 1
        assert patches[0].old_file == "original.txt"
        assert patches[0].new_file == "modified.txt"
        assert len(patches[0].hunks) == 1
        assert patches[0].hunks[0].old_start == 1

    def test_validate_patch_valid(self):
        engine = PatchEngine()
        patch = Patch(
            old_file="test.py",
            new_file="test.py",
            hunks=[
                Hunk(
                    old_start=1,
                    old_lines=2,
                    new_start=1,
                    new_lines=2,
                    content="@@ -1,2 +1,2 @@\n line1\n-line2\n+line2 modified\n"
                )
            ]
        )
        target_content = "line1\nline2\nline3\n"

        result = engine.validate_patch(patch, target_content)

        assert result.valid is True
        assert len(result.errors) == 0

    def test_validate_patch_invalid(self):
        engine = PatchEngine()
        patch = Patch(
            old_file="test.py",
            new_file="test.py",
            hunks=[
                Hunk(
                    old_start=100,
                    old_lines=10,
                    new_start=100,
                    new_lines=10,
                    content="@@ -100,10 +100,10 @@\n"
                )
            ]
        )
        target_content = "line1\nline2\nline3\n"

        result = engine.validate_patch(patch, target_content)

        assert len(result.warnings) > 0

    def test_apply_patch(self):
        engine = PatchEngine()
        patch = Patch(
            old_file="test.py",
            new_file="test.py",
            hunks=[
                Hunk(
                    old_start=2,
                    old_lines=1,
                    new_start=2,
                    new_lines=1,
                    content="@@ -2,1 +2,1 @@\n-line2\n+line2 modified\n"
                )
            ]
        )
        target_content = "line1\nline2\nline3\n"

        result, validation = engine.apply_patch(target_content, patch)

        assert "line2 modified" in result
        assert validation.valid is True

    def test_preview_diff(self):
        engine = PatchEngine()
        old = "line1\nline2\nline3\n"
        new = "line1\nline2 modified\nline3\n"

        preview = engine.preview_diff(old, new, "original", "modified")

        assert preview.additions == 1
        assert preview.deletions == 1
        assert "--- original" in preview.unified_diff
        assert "+++ modified" in preview.unified_diff

    def test_rollback_last_change(self):
        engine = PatchEngine()
        patch = Patch(
            old_file="test.py",
            new_file="test.py",
            hunks=[
                Hunk(
                    old_start=2,
                    old_lines=1,
                    new_start=2,
                    new_lines=1,
                    content="@@ -2,1 +2,1 @@\n-line2\n+line2 modified\n"
                )
            ]
        )
        target_content = "line1\nline2\nline3\n"

        result, _ = engine.apply_patch(target_content, patch)
        rolled_back, path = engine.rollback_last_change()

        assert rolled_back == target_content
        assert path == Path("test.py")

    def test_rollback_empty_history(self):
        engine = PatchEngine()

        result = engine.rollback_last_change()

        assert result is None

    def test_get_history(self):
        engine = PatchEngine()
        patch = Patch(
            old_file="test.py",
            new_file="test.py",
            hunks=[
                Hunk(
                    old_start=1,
                    old_lines=1,
                    new_start=1,
                    new_lines=1,
                    content="@@ -1,1 +1,1 @@\n-line1\n+line1 modified\n"
                )
            ]
        )

        engine.apply_patch("line1\n", patch)

        history = engine.get_history()

        assert len(history) == 1
        assert "test.py" in history[0]["file_path"]

    def test_clear_history(self):
        engine = PatchEngine()
        patch = Patch(
            old_file="test.py",
            new_file="test.py",
            hunks=[
                Hunk(
                    old_start=1,
                    old_lines=1,
                    new_start=1,
                    new_lines=1,
                    content="@@ -1,1 +1,1 @@\n-line1\n+line1 modified\n"
                )
            ]
        )

        engine.apply_patch("line1\n", patch)
        engine.clear_history()

        assert len(engine.get_history()) == 0
