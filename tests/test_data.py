"""Tests for the data module."""

import pytest

from finance_couscous.data import get_asx_ticker


class TestGetAsxTicker:
    """Tests for get_asx_ticker function."""

    def test_adds_ax_suffix(self) -> None:
        """Should add .AX suffix to plain symbols."""
        assert get_asx_ticker("CBA") == "CBA.AX"
        assert get_asx_ticker("bhp") == "BHP.AX"
        assert get_asx_ticker("csl") == "CSL.AX"

    def test_preserves_existing_suffix(self) -> None:
        """Should not modify symbols already ending with .AX."""
        assert get_asx_ticker("CBA.AX") == "CBA.AX"
        assert get_asx_ticker("bhp.ax") == "BHP.AX"

    def test_handles_whitespace(self) -> None:
        """Should strip whitespace from symbols."""
        assert get_asx_ticker("  CBA  ") == "CBA.AX"
        assert get_asx_ticker(" BHP.AX ") == "BHP.AX"

    def test_uppercase_conversion(self) -> None:
        """Should convert symbols to uppercase."""
        assert get_asx_ticker("cba") == "CBA.AX"
        assert get_asx_ticker("Bhp") == "BHP.AX"
