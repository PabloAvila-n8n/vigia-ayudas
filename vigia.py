"""Vigía de ayudas.

Cada mañana mira la Base de Datos Nacional de Subvenciones (BDNS),
se queda con las convocatorias nuevas de Castilla y León que contienen
alguna de las palabras de palabras.txt y abre un aviso (issue) en GitHub
con la lista. GitHub te manda ese aviso por correo.

No usa ninguna librería externa ni ninguna contraseña.
"""

import datetime
import json
import os
import urllib.parse
import urllib.request

API = "https://www.infosubvenciones.es/bdnstrans/api/convocatorias/busqueda"
FICHA = "https://www.infosubvenciones.es/bdnstrans/GE/es/convocatorias/{}"
REGION_CYL = 29  # ES41 - Castilla y León
DIAS_ATRAS = 7
VISTAS = "vistas.json"


def leer_palabras():
    with open("palabras.txt", encoding="utf-8") as f:
        lineas = [l.strip().lower() for l in f]
    return [l for l in lineas if l and not l.startswith("#")]


def leer_vistas():
    if not os.path.exists(VISTAS):
        return set()
    with open(VISTAS, encoding="utf-8") as f:
        return set(json.load(f))


def guardar_vistas(vistas):
    with open(VISTAS, "w", encoding="utf-8") as f:
        json.dump(sorted(vistas), f, ensure_ascii=False, indent=0)


def buscar_convocatorias():
    desde = (datetime.date.today() - datetime.timedelta(days=DIAS_ATRAS)).strftime("%d/%m/%Y")
    resultados, pagina = [], 0
    while True:
        params = urllib.parse.urlencode({
            "page": pagina, "pageSize": 100, "order": "fechaRecepcion",
            "direccion": "desc", "vpd": "GE", "regiones": REGION_CYL,
            "fechaDesde": desde,
        })
        with urllib.request.urlopen(f"{API}?{params}", timeout=60) as r:
            datos = json.load(r)
        resultados += datos.get("content", [])
        if datos.get("last", True) or pagina >= 9:
            return resultados
        pagina += 1


def crear_aviso(titulo, cuerpo):
    repo = os.environ["GITHUB_REPOSITORY"]
    peticion = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues",
        data=json.dumps({
            "title": titulo,
            "body": cuerpo,
            "assignees": [repo.split("/")[0]],
        }).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github+json",
        },
        method="POST",
    )
    with urllib.request.urlopen(peticion, timeout=60) as r:
        print("Aviso creado:", json.load(r)["html_url"])


def main():
    palabras = leer_palabras()
    vistas = leer_vistas()
    todas = buscar_convocatorias()
    nuevas = [c for c in todas if c["numeroConvocatoria"] not in vistas]
    encajan = [c for c in nuevas
               if not palabras or any(p in c["descripcion"].lower() for p in palabras)]

    print(f"Revisadas {len(todas)} convocatorias de los últimos {DIAS_ATRAS} días; "
          f"{len(nuevas)} nuevas; {len(encajan)} encajan con tus palabras.")

    if encajan:
        hoy = datetime.date.today().strftime("%d/%m/%Y")
        n = len(encajan)
        lineas = [f"**{n} {'convocatoria nueva' if n == 1 else 'convocatorias nuevas'}** en Castilla y León que encaja{'' if n == 1 else 'n'} con tus palabras.\n"]
        for c in encajan:
            lineas.append(
                f"- **{c['descripcion'][:220]}**  \n"
                f"  {c['nivel2']} · publicada el {c['fechaRecepcion']} · "
                f"[ficha en la BDNS]({FICHA.format(c['numeroConvocatoria'])})"
            )
        crear_aviso(f"Ayudas nuevas · {hoy} · {len(encajan)}", "\n".join(lineas))

    guardar_vistas(vistas | {c["numeroConvocatoria"] for c in todas})


if __name__ == "__main__":
    main()
