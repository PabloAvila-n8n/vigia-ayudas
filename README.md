# Vigía de ayudas

Plantilla del curso **Claude a fondo** de Pablo G. Suárez.

Un sistema en tres piezas que trabaja solo:

1. **Claude lo monta.** Le cuentas a qué se dedica tu empresa y él escribe las palabras que hay que vigilar y tu perfil, y lo sube aquí.
2. **GitHub lo ejecuta.** Cada mañana, de lunes a viernes, el programa revisa la Base de Datos Nacional de Subvenciones y deja lo que encuentra en `resultado.md`. Sin contraseñas y sin gastar tokens.
3. **Claude lo analiza.** Lee el resultado y te dice qué ayudas encajan con tu empresa, por qué y qué plazo tienen.

## Ponlo en marcha
1. Arriba a la derecha, **Use this template › Create a new repository**. Nombre: `mi-vigia`. Elige **Private**. **Create repository**.
2. En Claude, en un chat nuevo:

   > Monta mi vigía de ayudas. Mi repositorio de GitHub es TU-USUARIO/mi-vigia. Mi empresa: [a qué os dedicáis, dónde estáis, cuántos sois y qué os gustaría financiar].

3. Claude lo adapta, GitHub lo ejecuta y Claude te cuenta qué ha encontrado.

## Qué hay aquí
| Archivo | Qué es |
|---|---|
| `perfil.md` | Tu empresa, contada por Claude |
| `palabras.txt` | Las palabras que vigila |
| `vigia.py` | El programa |
| `resultado.md` | Lo que encontró la última vez |
| `CLAUDE.md` | Las instrucciones que sigue Claude en este repositorio |

Para verlo trabajar: pestaña **Actions**. Para lanzarlo a mano: **Actions › Vigía de ayudas › Run workflow**. Para pararlo: **Actions › Vigía de ayudas › «…» › Disable workflow**.
