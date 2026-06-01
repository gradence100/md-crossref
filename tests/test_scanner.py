"""Tests for md-graph scanner."""

import os
import tempfile
import pytest

from md_graph.scanner import (
    collect_md_files,
    _find_references,
    scan_dependencies,
    generate_report,
    exclude_dirs,
)


class TestCollectMdFiles:
    def test_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = collect_md_files(tmp)
            assert result == {}

    def test_single_md_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "test.md"), "w").close()
            result = collect_md_files(tmp)
            assert "test.md" in result
            assert len(result) == 1

    def test_skip_excluded_dirs(self):
        for excluded in ['.git', '__pycache__', 'node_modules']:
            with tempfile.TemporaryDirectory() as tmp:
                os.makedirs(os.path.join(tmp, excluded))
                open(os.path.join(tmp, excluded, "ignored.md"), "w").close()
                open(os.path.join(tmp, "real.md"), "w").close()
                result = collect_md_files(tmp)
                assert "real.md" in result
                assert excluded + "/ignored.md" not in result

    def test_recursive(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "subdir"))
            open(os.path.join(tmp, "root.md"), "w").close()
            open(os.path.join(tmp, "subdir", "nested.md"), "w").close()
            result = collect_md_files(tmp)
            assert "root.md" in result
            assert "subdir/nested.md" in result


class TestFindReferences:
    def setup_method(self):
        self.known = {"readme.md", "guide.md", "api.md", "changelog.md"}

    def test_markdown_link(self):
        result = _find_references(
            "See [the guide](guide.md) for details.",
            self.known, "readme.md"
        )
        assert result == {"guide.md"}

    def test_backtick_reference(self):
        result = _find_references(
            "Check `api.md` for the full list.",
            self.known, "readme.md"
        )
        assert result == {"api.md"}

    def test_plain_text_mention(self):
        result = _find_references(
            "See readme.md and changelog.md for more.",
            self.known, "guide.md"
        )
        assert result == {"readme.md", "changelog.md"}

    def test_self_reference_excluded(self):
        result = _find_references(
            "Check readme.md for info.",
            self.known, "readme.md"
        )
        assert result == set()

    def test_unknown_file_not_included(self):
        result = _find_references(
            "See [missing](missing.md) for more.",
            self.known, "readme.md"
        )
        assert result == set()

    def test_anchor_stripped(self):
        result = _find_references(
            "See [guide](guide.md#section-1).",
            self.known, "readme.md"
        )
        assert result == {"guide.md"}

    def test_query_params_stripped(self):
        result = _find_references(
            "See [guide](guide.md?t=123).",
            self.known, "readme.md"
        )
        assert result == {"guide.md"}


class TestScanDependencies:
    def test_no_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref_by, ref_to, files = scan_dependencies(tmp)
            assert len(files) == 0

    def test_simple_cross_ref(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "a.md"), "w") as f:
                f.write("See [b](b.md) for details.")
            with open(os.path.join(tmp, "b.md"), "w") as f:
                f.write("See [a](a.md) for context.")

            ref_by, ref_to, files = scan_dependencies(tmp)
            assert "a.md" in ref_to
            assert "b.md" in ref_to
            assert "b.md" in ref_by["a.md"]
            assert "a.md" in ref_by["b.md"]

    def test_orphan_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "connected.md"), "w") as f:
                f.write("See [orphan](orphan.md).")
            with open(os.path.join(tmp, "orphan.md"), "w") as f:
                f.write("Alone.")

            ref_by, ref_to, files = scan_dependencies(tmp)
            report = generate_report(ref_by, ref_to, files)

            # connected.md is a leaf source (outbound, no inbound)
            assert report['summary']['leaf_sources'] == 1
            # No orphans - orphan.md IS referenced
            assert report['summary']['orphan_files'] == 0


class TestGenerateReport:
    def test_empty_report(self):
        report = generate_report({}, {}, {})
        assert report['summary']['files_scanned'] == 0
        assert report['summary']['total_cross_references'] == 0

    def test_basic_report_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "main.md"), "w") as f:
                f.write("# Main\nSee [other](other.md).")
            with open(os.path.join(tmp, "other.md"), "w") as f:
                f.write("# Other")

            ref_by, ref_to, files = scan_dependencies(tmp)
            report = generate_report(ref_by, ref_to, files)

            assert report['summary']['files_scanned'] == 2
            assert report['summary']['total_cross_references'] == 1
            assert 'summary' in report
            assert 'most_referenced' in report
            assert 'orphans' in report
            assert 'leaf_sources' in report
            assert 'all_files' in report
