import subprocess
import sys
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
MARKER_PATH = BASE_DIR / "ultima_ejecucion.txt"
SCRIPT_PATH = BASE_DIR / "rellenar_formulario.py"


def last_execution_date() -> str | None:
    if not MARKER_PATH.exists():
        return None
    try:
        return MARKER_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return None


def main() -> int:
    today = datetime.now().astimezone().strftime("%Y-%m-%d")
    if last_execution_date() == today:
        print("El formulario ya se ejecuto hoy.")
        return 0

    result = subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--exit-after-fill"],
        cwd=str(BASE_DIR),
        check=False,
    )
    if result.returncode != 0:
        print("El formulario no se pudo completar hoy.")
        return result.returncode

    MARKER_PATH.write_text(today + "\n", encoding="utf-8")
    print("Formulario completado y marcado para hoy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
