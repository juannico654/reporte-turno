# Autorrelleno del reporte de jornada laboral

Aplicacion local que abre el formulario de Asana y rellena los datos configurados con Playwright. No utiliza Selenium y no pulsa el boton **Submit**.

## Requisitos

- Windows
- Python 3.10 o posterior
- Playwright para Python
- Chromium de Playwright

Instalacion:

```bat
python -m pip install -r requirements.txt
python -m playwright install chromium
```

## Inicio rapido

1. Ejecuta `iniciar.bat`.
2. Se abre el panel local en `http://127.0.0.1:8000/`.
3. Revisa o modifica los datos.
4. Pulsa **Abrir y rellenar Asana**.
5. Revisa el formulario y pulsa **Submit** manualmente cuando corresponda.

Tambien puedes ejecutar directamente:

```bat
python rellenar_formulario.py
```

## Datos configurables

Los datos se muestran en el panel web y se guardan en `config.json`:

- Nombre del trabajador
- Numero de cedula
- Cargo
- Direccion de email
- Gerencia o direccion
- Cargo al que reporta
- Equipo de trabajo
- Forma de trabajo
- Lugar y sede de trabajo
- Horario laboral
- Grupo de trabajo
- Si desea reportar una novedad

Copia `config.example.json` como `config.json` y completa tus datos antes de iniciar el panel:

```bat
copy config.example.json config.json
```

`config.json` esta excluido del repositorio para evitar subir datos personales.

## Datos automaticos

Al iniciar el proceso se captura:

- Fecha actual del equipo
- Hora actual del equipo al ejecutar el BAT
- Horario habitual segun el dia, cuando esta seleccionado `Automatico segun el dia`

La hora se escribe en formato compatible con Asana, por ejemplo `9:35am`.

Los lunes a jueves se usa `6:30 a.m a 4:00 p.m - 1 hora de almuerzo`. Los viernes se usa `6:30 a.m a 3:30 p.m - 1 hora de almuerzo (Viernes)`.

## Archivos principales

- `index.html`: panel para editar los datos
- `server.py`: servidor local y endpoints de configuracion
- `rellenar_formulario.py`: navegador Playwright y autorrelleno
- `config.json`: datos configurados
- `iniciar.bat`: inicia el panel
- `test_rellenar_formulario.py`: pruebas de configuracion y horarios

## Pruebas

```bat
python -m unittest -v
```

## Ejecucion automatica al iniciar sesion

Para registrar el proceso en el inicio de sesion de Windows:

```bat
configurar_inicio_sesion.bat
```

El equipo crea una tarea de Windows que se ejecuta una vez al iniciar sesion. El archivo `ultima_ejecucion.txt` guarda la fecha de la ultima ejecucion exitosa y evita repetir el formulario durante el mismo dia.

Para ejecutar la comprobacion manualmente sin esperar al siguiente inicio de sesion:

```bat
iniciar_diario.bat
```

## Estado actual

La tarea esta configurada como:

- Nombre: `ReporteTurno-Autorrelleno`
- Tipo de disparador: inicio de sesion del usuario actual
- Estado: lista para ejecutarse
- Ejecucion manual: `iniciar_diario.bat`

La ejecucion automatica ocurre justo despues del inicio de sesion. No se ejecutara una segunda vez el mismo dia si `ultima_ejecucion.txt` contiene la fecha actual.

El marcador solo se crea si el autorrelleno termina correctamente. Si el navegador se cerrara o el proceso fallara, el dia no quedara marcado y se podria volver a intentar al iniciar sesion de nuevo.

## Archivos adicionales

- `daily_launcher.py`: controla una ejecucion exitosa por dia
- `iniciar_diario.bat`: ejecuta manualmente la comprobacion diaria
- `configurar_inicio_sesion.bat`: instala la tarea de inicio de sesion
- `configurar_inicio_sesion.ps1`: crea o reemplaza la tarea programada
- `ultima_ejecucion.txt`: registra la fecha de la ultima ejecucion correcta
