"""Vigía de ayudas.

Cada mañana mira la Base de Datos Nacional de Subvenciones (BDNS), se queda
con las convocatorias de Castilla y León que contienen alguna de las palabras
de palabras.txt y deja el resultado en resultado.md, dentro de este
repositorio, para que Claude lo lea y lo analice. Si hay convocatorias nuevas
abre además un aviso (issue), que GitHub manda por correo.

No usa ninguna librería externa ni ninguna contraseña.
"""

import datetime
import json
import os
import urllib.parse
import urllib.request

API = "https://www.infosubvenciones.es/bdnstrans/api/convocatorias"
FICHA = "https://www.infosubvenciones.es/bdnstrans/GE/es/convocatorias/{}"
REGION_CYL = 29   # ES41 - Castilla y León
DIAS_ATRAS = 30   # ventana que se revisa
MAX_DETALLE = 20  # como mucho, cuántas se detallan en el resultado
VISTAS = "vistas.json"
RESULTADO = "resultado.md"


def pedir(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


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
        datos = pedir(f"{API}/busqueda?{params}")
        resultados += datos.get("content", [])
        if datos.get("last", True) or pagina >= 9:
            return resultados
        pagina += 1


def detalle(numero):
    try:
        return pedir(f"{API}?numConv={numero}&vpd=GE")
    except Exception:
        return {}


def lista(d, clave):
    return ", ".join(x.get("descripcion", "").strip().capitalize() for x in d.get(clave) or []) or "No consta"


def ficha_md(c, nueva):
    d = detalle(c["numeroConvocatoria"])
    presupuesto = d.get("presupuestoTotal")
    presupuesto = f"{presupuesto:,.0f} €".replace(",", ".") if presupuesto else "No consta"
    fin = d.get("fechaFinSolicitud") or d.get("textFin") or "No consta"
    inicio = d.get("fechaInicioSolicitud") or d.get("textInicio") or "No consta"
    return "\n".join([
        f"### {'🆕 ' if nueva else ''}{c['descripcion'].strip()}",
        f"- **Convoca:** {c['nivel2']} · {c.get('nivel3') or ''}",
        f"- **Publicada:** {c['fechaRecepcion']}",
        f"- **Plazo de solicitud:** desde {inicio} hasta {fin}",
        f"- **Presupuesto total:** {presupuesto}",
        f"- **Quién puede pedirla:** {lista(d, 'tiposBeneficiarios')}",
        f"- **Sectores:** {lista(d, 'sectores')}",
        f"- **Finalidad:** {d.get('descripcionFinalidad') or 'No consta'}",
        f"- **Bases reguladoras:** {d.get('urlBasesReguladoras') or 'No consta'}",
        f"- **Ficha oficial:** {FICHA.format(c['numeroConvocatoria'])}",
        "",
    ])


def crear_aviso(titulo, cuerpo):
    repo = os.environ.get("GITHUB_REPOSITORY")
    token = os.environ.get("GITHUB_TOKEN")
    if not repo or not token:
        print("(Sin GitHub: no se crea el aviso)")
        return
    peticion = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/issues",
        data=json.dumps({
            "title": titulo,
            "body": cuerpo,
            "assignees": [repo.split("/")[0]],
        }).encode(),
        headers={
            "Authorization": f"Bearer {token}",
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
    encajan = [c for c in todas
               if not palabras or any(p in c["descripcion"].lower() for p in palabras)]
    nuevas = [c for c in encajan if c["numeroConvocatoria"] not in vistas]
    anteriores = [c for c in encajan if c["numeroConvocatoria"] in vistas]

    hoy = datetime.date.today().strftime("%d/%m/%Y")
    print(f"Revisadas {len(todas)} convocatorias de los últimos {DIAS_ATRAS} días; "
          f"{len(encajan)} encajan con tus palabras; {len(nuevas)} son nuevas.")

    md = [
        f"# Resultado del vigía · {hoy}",
        "",
        f"Revisadas **{len(todas)}** convocatorias de Castilla y León de los últimos {DIAS_ATRAS} días. "
        f"**{len(encajan)}** contienen alguna de tus palabras. **{len(nuevas)}** son nuevas desde la última vez.",
        "",
        f"## Nuevas desde la última vez ({len(nuevas)})",
        "",
    ]
    md += [ficha_md(c, True) for c in nuevas[:MAX_DETALLE]] or ["Ninguna.", ""]
    resto = max(0, MAX_DETALLE - len(nuevas))
    md += [f"## Ya vistas, de los últimos {DIAS_ATRAS} días ({len(anteriores)})", ""]
    md += [ficha_md(c, False) for c in anteriores[:resto]] or ["Ninguna.", ""]

    with open(RESULTADO, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    if nuevas:
        n = len(nuevas)
        cuerpo = [f"**{n} {'convocatoria nueva' if n == 1 else 'convocatorias nuevas'}** en Castilla y León "
                  f"que encaja{'' if n == 1 else 'n'} con tus palabras. El detalle está en `resultado.md`.\n"]
        cuerpo += [f"- **{c['descripcion'].strip()[:220]}**  \n  {c['nivel2']} · publicada el {c['fechaRecepcion']} · "
                   f"[ficha en la BDNS]({FICHA.format(c['numeroConvocatoria'])})" for c in nuevas]
        crear_aviso(f"Ayudas nuevas · {hoy} · {n}", "\n".join(cuerpo))

    guardar_vistas(vistas | {c["numeroConvocatoria"] for c in encajan})


if __name__ == "__main__":
    main()
