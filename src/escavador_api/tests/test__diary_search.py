"""Test official-diary search calls."""
import os
import unittest
from escavador_api.data import EscavadorAPI


ESCAVADOR_AUTH_TOKEN = os.getenv("ESCAVADOR_AUTH_TOKEN")
"""Escavador API authentication token."""

QUERY = '"roubo de carga"'
"""Narrow diary term. A single common word returns an empty page."""


class TestDiarySearchAPI(unittest.TestCase):
    """One real busca page and one real diary page."""

    def setUp(self):
        """Open an authenticated client."""
        self.escavador_api = EscavadorAPI(ESCAVADOR_AUTH_TOKEN)

    def test_search_official_diaries(self):
        """A diary search page returns items, links, and paginator."""
        result = self.escavador_api.search_official_diaries(
            query=QUERY, page=1, limit=1, sort="d")
        self.assertIn("items", result)
        self.assertIn("links", result)
        self.assertIn("paginator", result)
        self.assertIsInstance(result["items"], list)

    def test_get_official_diary_page(self):
        """The first diary hit opens one diary page with movements."""
        search = self.escavador_api.search_official_diaries(
            query=QUERY, page=1, limit=1, sort="d")
        self.assertGreater(len(search["items"]), 0)
        hit = search["items"][0]
        diary_id = hit.get("diario_id") or hit.get("id")
        page = hit.get("numero_pagina") or 1
        diary = self.escavador_api.get_official_diary_page(
            diary_id=diary_id, page=page)
        self.assertIn("movimentacoes", diary)
        self.assertIn("id", diary)
