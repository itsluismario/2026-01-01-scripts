# 2026-01-01-scripts

Scripts de práctica para UBC 522: un script de línea de comandos hecho con **click** y gestionado con **uv**, más un resumen de estudio sobre entornos virtuales, dependencias y pipelines.

## Uso

```bash
uv sync                                   # crea .venv e instala las dependencias de uv.lock
uv run sum.py --num1 2 --num2 3           # imprime 5
```

`sum.py` define una función `sum(x, y)` y un comando de click (`main`) con dos opciones, `--num1` y `--num2`, de tipo entero.

---

# Resumen de estudio

## 1. Entorno virtual con `venv` + `pip`

```bash
python3 -m venv venv              # crear el entorno
source venv/bin/activate          # activar (macOS/Linux)
# venv\Scripts\Activate.ps1       # activar (Windows PowerShell)
pip install click                 # instalar click
python -c "import click; print(click.__version__)"   # comprobar
pip freeze > requirements.txt     # guardar dependencias
deactivate                        # salir del entorno
```

**Eliminar un venv:** es solo una carpeta. Primero `deactivate` y luego `rm -rf venv` (Windows: `Remove-Item -Recurse -Force venv`). Tu código no se toca, y con `requirements.txt` puedes recrear el entorno.

## 2. Lo mismo con `uv`

| Modo | Comandos |
|---|---|
| Proyecto (recomendado) | `uv init`, `uv add click`, `uv run script.py`, `uv remove click` |
| Venv suelto (estilo pip) | `uv venv`, `uv pip install click`, `uv pip uninstall click` |

`uv add` crea `.venv`, instala el paquete y lo apunta en `pyproject.toml` y `uv.lock`.

## 3. ¿Qué es cada pieza?

| Pieza | Qué es | ¿Lo edito yo? | ¿Va a git? |
|---|---|---|---|
| `uv` | El **package manager**: resuelve versiones, descarga e instala | — | — |
| `pyproject.toml` | Lo que **pido**: dependencias y rangos (`click>=8.5.1`) | Sí | Sí |
| `uv.lock` | Lo que **se resolvió exactamente**: versión fija, fuente (PyPI), hashes, dependencias de dependencias | No, lo genera uv | Sí |
| `.venv` | Donde **se instala** todo, aislado del sistema y de otros proyectos | No | No |

Aclaraciones:
- **TOML no es un package manager.** Es un formato de archivo, como JSON o YAML.
- **`uv.lock` no es donde se configura.** La configuración, incluidas las fuentes de paquetes, va en `pyproject.toml`.
- **El lock sirve para reproducir el entorno.** Con `uv sync`, cualquier persona obtiene exactamente las mismas versiones.

En este proyecto, `uv.lock` fija `click 8.5.1` desde `https://pypi.org/simple`, con el hash `sha256` de cada archivo.

## 4. Pipelines: click + archivos intermedios (pickle)

- **click** convierte cada script en un comando con argumentos, y eso permite dividir el análisis en pasos.
- **Archivos intermedios.** Cada paso guarda su resultado en un archivo que lee el siguiente paso.
- **uv** garantiza que todos los pasos usen las mismas versiones de paquetes.

```bash
uv run python scripts/01_descargar.py --url ...                  --salida data/raw.csv
uv run python scripts/02_limpiar.py   --entrada data/raw.csv     --salida data/clean.csv
uv run python scripts/03_entrenar.py  --entrada data/clean.csv   --salida results/modelo.pkl
uv run python scripts/04_evaluar.py   --modelo results/modelo.pkl --salida results/metricas.csv
```

`pickle.dump` / `pickle.load` guardan y cargan **objetos de Python**:

```python
import pickle
with open("modelo.pkl", "wb") as f:
    pickle.dump(modelo, f)
with open("modelo.pkl", "rb") as f:
    modelo = pickle.load(f)
```

Ideas clave:
- **Lo que separa las etapas es guardar resultados intermedios.** Pickle es solo uno de los formatos posibles.
- **Ventaja:** si cambias un paso, ese paso arranca desde el archivo anterior, sin volver a calcular todo desde el inicio.
- **Funciona en una sola dirección.** Si cambias un paso *anterior*, los archivos posteriores quedan desactualizados y hay que volver a correr todo lo que depende de él.
- **`make`** (Makefile) automatiza esto: vuelve a correr solo los pasos cuyas entradas cambiaron.
- **Formatos:** para tablas, usa CSV o Parquet, que son legibles y no dependen de la versión de Python. Para modelos u otros objetos, usa pickle o `joblib`.
- **Seguridad:** nunca abras un pickle de origen desconocido, porque puede ejecutar código.
