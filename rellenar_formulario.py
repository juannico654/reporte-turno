import re
import unicodedata
import sys
from datetime import datetime
import json
from pathlib import Path

from playwright.sync_api import Page, sync_playwright


FORM_URL = "https://form.asana.com/?k=WGw15u-lXbBnkEa_Dw0pAQ&d=1204083449956184"
CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


DEFAULT_CONFIG = {
    "nombre": "Nicolas Castillo",
    "cedula": "1193123161",
    "cargo": "Aprendiz",
    "fecha": "Hoy",
    "gerencia": "Gerente De Tecnologia",
    "reporta_a": "Jefe De Aseguramiento De Calidad De Software",
    "equipo": "Equipo Administrativo",
    "laborando": "Presencial",
    "lugar": "Sede Administrativa",
    "sede": "Sede administrativa Bogota",
    "horario": "Automatico segun el dia",
    "grupo": "100% Presencial - Presencial todos los dias",
    "novedad": "No",
    "email": "jnicolascl7@gmail.com",
}


def normalize(value: str) -> str:
    without_accents = unicodedata.normalize("NFKD", value)
    plain_text = "".join(character for character in without_accents if not unicodedata.combining(character))
    return " ".join(plain_text.casefold().split())


def schedule_for_day(weekday: int) -> str:
    if 0 <= weekday <= 3:
        return "6:30 a.m a 4:00 p.m - 1 hora de almuerzo"
    if weekday == 4:
        return "6:30 a.m a 3:30 p.m - 1 hora de almuerzo (Viernes)"
    raise RuntimeError("No se indico un horario laboral para sabado o domingo.")


def choose_dropdown(page: Page, label_fragment: str, expected_value: str) -> None:
    pattern = re.compile(re.escape(label_fragment), re.IGNORECASE)
    dropdown = page.get_by_role("button", name=pattern).last
    dropdown.wait_for(state="visible")

    if dropdown.get_attribute("aria-expanded") != "true":
        dropdown.click(timeout=10000)

    options = page.get_by_role("option")
    options.first.wait_for(state="visible", timeout=15000)
    page.wait_for_timeout(300)
    for index in range(options.count()):
        option = options.nth(index)
        option.wait_for(state="visible", timeout=5000)
        text = option.text_content(timeout=5000) or ""
        if normalize(text) == normalize(expected_value):
            option.click(force=True)
            page.wait_for_timeout(300)
            return

    page.keyboard.press("Escape")
    raise RuntimeError(
        "No se encontro la opcion '{}' en '{}'.".format(expected_value, label_fragment)
    )


def execution_time_text(local_now: datetime) -> str:
    hour = local_now.hour % 12 or 12
    meridiem = "am" if local_now.hour < 12 else "pm"
    return "{}:{:02d}{}".format(hour, local_now.minute, meridiem)


def fill_date_and_time(page: Page, local_now: datetime) -> None:
    date_input = page.get_by_role(
        "textbox",
        name="Seleccione la fecha de su reporte",
    )
    date_input.fill(local_now.strftime("%m/%d/%Y"))

    date_input.click(force=True)
    page.wait_for_timeout(400)

    dialog = page.get_by_role("dialog")
    dialog.wait_for(state="visible", timeout=15000)

    due_time = page.locator('[aria-label="Due time"]')
    if due_time.count() == 0:
        clock_icon = dialog.locator('[data-testid="ClockIcon"]')
        if clock_icon.count() == 0:
            clock_icon = page.locator('[data-testid="ClockIcon"]')
        clock_icon.wait_for(state="visible", timeout=15000)
        clock_icon.click(force=True)
        due_time = page.locator('[aria-label="Due time"]')
        if due_time.count() == 0:
            due_time = page.locator('input.TimeTypeahead_1307593040_input')
    due_time.wait_for(state="visible", timeout=15000)
    due_time.fill(execution_time_text(local_now))
    due_time.press("Enter")
    page.wait_for_timeout(300)

    if dialog.count() and dialog.is_visible():
        page.keyboard.press("Escape")

    if date_input.input_value().strip() == "":
        raise RuntimeError("No se pudo ingresar la fecha del reporte.")


def fill_form(page: Page) -> None:
    local_now = datetime.now().astimezone()
    if CONFIG_PATH.exists():
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    else:
        config = DEFAULT_CONFIG

    schedule = config.get("horario", "Automatico segun el dia")
    if schedule == "Automatico segun el dia":
        schedule = schedule_for_day(local_now.weekday())

    page.goto(FORM_URL, wait_until="domcontentloaded")
    name_input = page.locator('[id="1208265916162013"]')
    number_input = page.locator('[id="1208286338273781"]')
    email_input = page.locator('[id="1208265916162014"]')
    name_input.wait_for()

    name_input.fill(config["nombre"])
    number_input.fill(config["cedula"])
    email_input.fill(config["email"])

    role_input = page.get_by_role("textbox", name="Escriba su cargo")
    role_input.fill(config["cargo"])

    report_date = local_now.strftime("%m/%d/%Y")
    fill_date_and_time(page, local_now)
    date_input = page.get_by_role("textbox", name="Seleccione la fecha de su reporte")

    choose_dropdown(page, "Gerencia", config["gerencia"])
    choose_dropdown(
        page,
        "cargo al que reporta",
        config["reporta_a"],
    )
    choose_dropdown(page, "equipo de trabajo", config["equipo"])
    choose_dropdown(page, "laborando hoy", config["laborando"])
    choose_dropdown(page, "lugar de trabajo", config["lugar"])
    choose_dropdown(page, "Seleccione la sede", config["sede"])
    choose_dropdown(page, "horario de su jornada", schedule)
    choose_dropdown(
        page,
        "grupo de Trabajo",
        config["grupo"],
    )
    choose_dropdown(page, "novedad", config["novedad"])

    if date_input.get_attribute("aria-invalid") == "true":
        raise RuntimeError("Asana no acepto la fecha ingresada: {}".format(report_date))


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            fill_form(page)
            print("Formulario rellenado. No se ha enviado.")
            if "--exit-after-fill" in sys.argv:
                return
            print("Navegador abierto. Cierra el navegador o presiona Ctrl+C para salir.")
            page.wait_for_timeout(86400000)
        except KeyboardInterrupt:
            print("Cerrando el navegador.")
        except Exception as error:
            if error.__class__.__name__ != "TargetClosedError":
                raise
            print("Navegador cerrado.")
        finally:
            browser.close()


if __name__ == "__main__":
    main()
