import unittest
import json
import tempfile
from unittest.mock import patch
from pathlib import Path

from datetime import datetime

from rellenar_formulario import (
    DEFAULT_CONFIG,
    execution_time_text,
    normalize,
    schedule_for_day,
)
import daily_launcher


class FormValueTests(unittest.TestCase):
    def test_daily_marker_reads_saved_date(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            marker = Path(temp_dir) / "ultima_ejecucion.txt"
            marker.write_text("2026-12-18\n", encoding="utf-8")
            with patch.object(daily_launcher, "MARKER_PATH", marker):
                self.assertEqual(daily_launcher.last_execution_date(), "2026-12-18")

    def test_execution_time_uses_asana_format(self) -> None:
        self.assertEqual(execution_time_text(datetime(2026, 12, 18, 9, 35)), "9:35am")
        self.assertEqual(execution_time_text(datetime(2026, 12, 18, 0, 5)), "12:05am")
        self.assertEqual(execution_time_text(datetime(2026, 12, 18, 21, 7)), "9:07pm")

    def test_default_config_has_all_form_fields(self) -> None:
        required = {
            "nombre",
            "cedula",
            "cargo",
            "fecha",
            "gerencia",
            "reporta_a",
            "equipo",
            "laborando",
            "lugar",
            "sede",
            "horario",
            "grupo",
            "novedad",
            "email",
        }
        self.assertTrue(required.issubset(DEFAULT_CONFIG))

    def test_config_file_is_valid_json(self) -> None:
        config_path = Path(__file__).with_name("config.json")
        config = json.loads(config_path.read_text(encoding="utf-8"))
        self.assertEqual(config["nombre"], "Nicolas Castillo")

    def test_weekdays_use_regular_schedule(self) -> None:
        expected = "6:30 a.m a 4:00 p.m - 1 hora de almuerzo"
        for weekday in range(4):
            with self.subTest(weekday=weekday):
                self.assertEqual(schedule_for_day(weekday), expected)

    def test_friday_uses_friday_schedule(self) -> None:
        self.assertEqual(
            schedule_for_day(4),
            "6:30 a.m a 3:30 p.m - 1 hora de almuerzo (Viernes)",
        )

    def test_weekends_have_no_configured_schedule(self) -> None:
        for weekday in (5, 6):
            with self.subTest(weekday=weekday):
                with self.assertRaises(RuntimeError):
                    schedule_for_day(weekday)

    def test_normalize_matches_accents_and_extra_spaces(self) -> None:
        self.assertEqual(
            normalize("100% Presencial - Presencial todos los dias"),
            normalize("100% Presencial - Presencial todos los días "),
        )


if __name__ == "__main__":
    unittest.main()
