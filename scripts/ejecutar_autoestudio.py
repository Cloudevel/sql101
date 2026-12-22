"""Ejecuta cuadernos de Jupyter (notebooks) de punta a punta, como lo haría la integración continua (CI).

¿Para qué sirve?
    Un cuaderno puede tener una celda que falle *a propósito* para enseñar cómo se ve un
    error de SQL. Esas celdas llevan la etiqueta ``raises-exception`` en sus metadatos.
    Este script ejecuta cada cuaderno y comprueba cuatro cosas:

    1. Que el archivo sea un cuaderno válido (formato nbformat).
    2. Que ninguna celda SIN la etiqueta falle. Si una falla, el cuaderno está roto.
    3. Que las celdas CON la etiqueta realmente fallen. Si una ya no falla, la explicación del
       cuaderno quedaría desactualizada: es una advertencia, y con --estricto es un error.
    4. Que ninguna salida de celda SIN etiqueta muestre un error de SQL. JupySQL (la extensión que
       permite escribir SQL en las celdas) a veces muestra el error como texto en vez de lanzar
       una excepción, y sin esta revisión pasaría inadvertido.

    Los cuadernos se ejecutan en memoria: el script NO modifica los archivos del repositorio.

Uso:
    python scripts/ejecutar_autoestudio.py --estricto autoestudio/0[0-9]_*.ipynb autoestudio/soluciones/0[0-9]_*_soluciones.ipynb
    python scripts/ejecutar_autoestudio.py --estricto [0-9][0-9]_*.ipynb soluciones/[0-9][0-9]_*_soluciones.ipynb

Opciones:
    --timeout N      segundos máximos por celda (600 por omisión).
    --estricto       convierte en error las advertencias (celdas etiquetadas que no fallan).

Código de salida: 0 si todo salió bien; 1 si algún cuaderno falló; 2 si no se encontró ningún cuaderno.
"""

import argparse
import glob
import os
import sys
import time

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

ETIQUETA = "raises-exception"


def _texto(salida):
    """Devuelve el texto visible de una salida de celda (stream o resultado)."""
    texto = salida.get("text", "") or salida.get("data", {}).get("text/plain", "")
    return "".join(texto) if isinstance(texto, list) else texto


def ejecutar(ruta, timeout):
    """Ejecuta un cuaderno. Devuelve (errores, advertencias, esperados)."""
    errores, advertencias = [], []
    nb = nbformat.read(ruta, as_version=4)
    nbformat.validate(nb)
    cliente = NotebookClient(
        nb,
        timeout=timeout,
        kernel_name="python3",
        allow_errors=False,  # las celdas con la etiqueta raises-exception se toleran igualmente
        resources={"metadata": {"path": os.path.dirname(ruta) or "."}},
    )
    try:
        cliente.execute()
    except CellExecutionError as exc:
        errores.append(f"una celda sin etiqueta falló ({exc.ename}): {str(exc.evalue).strip().splitlines()[0][:300]}")
        return errores, advertencias, 0
    esperados = 0
    for i, celda in enumerate(nb.cells):
        if celda.cell_type != "code":
            continue
        etiquetada = ETIQUETA in celda.get("metadata", {}).get("tags", [])
        fallo = any(o.get("output_type") == "error" for o in celda.get("outputs", []))
        if etiquetada and fallo:
            esperados += 1
        elif etiquetada and not fallo:
            advertencias.append(f"celda {i}: lleva la etiqueta {ETIQUETA} pero no falló")
        elif not etiquetada:
            # JupySQL a veces muestra el error de SQL como texto, sin lanzar excepción.
            for salida in celda.get("outputs", []):
                if "Error:" in _texto(salida):
                    errores.append(f"celda {i}: salida de error sin etiqueta: {_texto(salida)[:200]!r}")
    return errores, advertencias, esperados


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cuadernos", nargs="+", help="rutas o patrones de cuadernos .ipynb")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--estricto", action="store_true")
    args = ap.parse_args()

    rutas = sorted({r for patron in args.cuadernos for r in glob.glob(patron)})
    if not rutas:
        print("[ERROR] Ningún cuaderno coincide con los patrones dados.")
        return 2

    filas, fallas = [], 0
    for ruta in rutas:
        t0 = time.time()
        print(f"\n[EJECUTANDO] {ruta}", flush=True)
        try:
            errores, avisos, esperados = ejecutar(ruta, args.timeout)
        except Exception as exc:  # noqa: BLE001 - cualquier fallo debe reportarse con el nombre del cuaderno
            errores, avisos, esperados = [f"{type(exc).__name__}: {str(exc)[:300]}"], [], 0
        if args.estricto:
            errores, avisos = errores + avisos, []
        estado = "FALLÓ" if errores else "OK"
        fallas += bool(errores)
        for e in errores:
            print(f"::error file={ruta}::{e}")
        for a in avisos:
            print(f"::warning file={ruta}::{a}")
        print(f"[{estado}] {ruta} ({time.time() - t0:.0f} s; errores intencionales esperados: {esperados})")
        filas.append((ruta, estado, esperados, len(avisos)))

    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen:
        with open(resumen, "a", encoding="utf-8") as f:
            f.write("| Cuaderno | Estado | Errores intencionales | Avisos |\n|---|---|---|---|\n")
            for fila in filas:
                f.write("| " + " | ".join(str(x) for x in fila) + " |\n")
    print(f"\n[RESUMEN] {len(rutas) - fallas} de {len(rutas)} cuadernos sin problemas.")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
