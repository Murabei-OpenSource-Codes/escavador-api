"""Test class name fallback in ``TransformProcessData``."""
import copy
import os
import unittest
from escavador_api.data import EscavadorAPI
from escavador_api.transform import TransformProcessData


ESCAVADOR_AUTH_TOKEN = os.getenv("ESCAVADOR_AUTH_TOKEN")
"""Escavador API authentication token."""
TEST_PROCESS_NUMBER = os.getenv("TEST_PROCESS_NUMBER")
"""CNJ number used by process tests."""


def first_row(frame, column):
    """Return ``column`` of the first row of ``frame``."""
    return frame[column].iloc[0]


class TestClassNameFallback(unittest.TestCase):
    """Test ``class_name`` fallback to ``capa.classe``."""

    @classmethod
    def setUpClass(cls):
        """Initialize API client and fetch process data by CNJ."""
        cls.escavador_api = EscavadorAPI(ESCAVADOR_AUTH_TOKEN)
        cls.process_data = cls.escavador_api.get_process_info(
            process_number=TEST_PROCESS_NUMBER)

    def _sources_with_capa_classe(self) -> list[dict]:
        """Return sources whose ``capa`` carries ``classe``."""
        return [
            source for source in self.process_data.get("fontes", [])
            if isinstance(source.get("capa"), dict)
            and source["capa"].get("classe")]

    def test_extract_capa_info_uses_capa_classe(self):
        """Without ``classe_normalizada`` the cover class is used."""
        sources = [
            source for source in self._sources_with_capa_classe()
            if not (source["capa"].get("classe_normalizada") or {})
            .get("nome")]
        self.assertTrue(sources)

        for source in sources:
            capa_info = TransformProcessData.extract_capa_info(
                source_data=source)
            self.assertEqual(
                capa_info["class_name"], source["capa"]["classe"])
            self.assertIsNone(capa_info["class_code"])
            self.assertIsNone(capa_info["class_name_full"])

            subject = source["capa"].get("assunto_principal_normalizado") or {}
            if subject.get("nome"):
                self.assertEqual(
                    capa_info["subject_name"], subject["nome"])

    def test_extract_capa_info_null_capa(self):
        """A source with ``capa: null`` keeps every field empty."""
        null_capa_sources = [
            source for source in self.process_data.get("fontes", [])
            if source.get("capa") is None]
        if null_capa_sources:
            source = null_capa_sources[0]
        else:
            source = copy.deepcopy(self.process_data["fontes"][0])
            source["capa"] = None

        capa_info = TransformProcessData.extract_capa_info(
            source_data=source)
        self.assertIsNone(capa_info["class_name"])
        self.assertIsNone(capa_info["class_code"])
        self.assertIsNone(capa_info["class_name_full"])
        self.assertIsNone(capa_info["subject_name"])

    def test_process_by_cnj_keeps_class_name(self):
        """The lookup by CNJ number does not write the placeholder."""
        result = TransformProcessData.process(
            process_data=copy.deepcopy(self.process_data))
        process_by_court = result["process_by_court"]
        process_frame = result["process"]

        self.assertGreaterEqual(len(process_by_court), 1)
        self.assertEqual(len(process_frame), 1)

        classes_by_grade = {}
        for source in self._sources_with_capa_classe():
            grade = source.get("grau")
            capa = source["capa"]
            normalized_name = (
                (capa.get("classe_normalizada") or {}).get("nome"))
            classes_by_grade.setdefault(grade, set()).add(
                normalized_name or capa["classe"])

        self.assertTrue(classes_by_grade)
        for grade, valid_names in classes_by_grade.items():
            grade_rows = process_by_court.loc[
                process_by_court["court_grade"] == grade]
            self.assertEqual(len(grade_rows), 1)
            class_name = first_row(grade_rows, "class_name")
            self.assertNotEqual(class_name, "Sem informação")
            self.assertIn(class_name, valid_names)

        highest_grade = process_by_court["court_grade"].max()
        highest_row = process_by_court.loc[
            process_by_court["court_grade"] == highest_grade]
        self.assertEqual(
            first_row(process_frame, "class_name"),
            first_row(highest_row, "class_name"))

        if 1 in classes_by_grade:
            grade_one = process_by_court.loc[
                process_by_court["court_grade"] == 1]
            self.assertEqual(
                first_row(process_frame, "first_court_class_name"),
                first_row(grade_one, "class_name"))
            self.assertNotEqual(
                first_row(process_frame, "first_court_class_name"),
                "Sem informação")

    def test_classe_normalizada_wins_over_capa_classe(self):
        """A normalized class name is kept over ``capa.classe``."""
        payload = copy.deepcopy(self.process_data)
        target_grades = set()
        for source in payload.get("fontes", []):
            capa = source.get("capa")
            if isinstance(capa, dict) and capa.get("classe"):
                target_grades.add(source.get("grau"))
                capa["classe_normalizada"] = {
                    "codigo_cnj": "37",
                    "nome": "Classe Normalizada Teste",
                    "path_completo": "PROCESSO > Classe Normalizada Teste"}

        self.assertTrue(target_grades)
        result = TransformProcessData.process(process_data=payload)
        process_by_court = result["process_by_court"]
        for grade in target_grades:
            grade_rows = process_by_court.loc[
                process_by_court["court_grade"] == grade]
            self.assertEqual(
                first_row(grade_rows, "class_name"),
                "Classe Normalizada Teste")
            self.assertEqual(first_row(grade_rows, "class_code"), "37")
            self.assertEqual(
                first_row(grade_rows, "class_name_full"),
                "PROCESSO > Classe Normalizada Teste")

    def test_no_class_keeps_placeholder(self):
        """With no class in either field the placeholder stays."""
        payload = copy.deepcopy(self.process_data)
        for source in payload.get("fontes", []):
            capa = source.get("capa")
            if isinstance(capa, dict):
                capa.pop("classe", None)
                capa.pop("classe_normalizada", None)

        result = TransformProcessData.process(process_data=payload)
        for class_name in result["process_by_court"]["class_name"]:
            self.assertEqual(class_name, "Sem informação")
        self.assertEqual(
            first_row(result["process"], "class_name"),
            "Sem informação")
