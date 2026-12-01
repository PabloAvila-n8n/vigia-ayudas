# Vigía de ayudas

Plantilla del curso **Claude a fondo** de Pablo G. Suárez.

Cada mañana, de lunes a viernes, este programa revisa la Base de Datos Nacional de Subvenciones, se queda con las convocatorias nuevas de Castilla y León que contienen alguna de tus palabras y te abre un aviso en la pestaña **Issues**. GitHub te lo manda por correo.

No usa contraseñas y no gasta tokens: es código normal que corre en los servidores de GitHub.

## Ponlo en marcha
1. Arriba a la derecha, **Use this template › Create a new repository**.
2. Ponle nombre, elige **Private** y pulsa **Create repository**.
3. En tu copia: pestaña **Actions › Vigía de ayudas › Run workflow**.
4. En un minuto tendrás tu primer aviso en **Issues** y en tu correo.

## Adáptalo a tu empresa
- **Tus palabras:** edita `palabras.txt` (el lápiz), una por línea, y pulsa **Commit changes**. Se vuelve a ejecutar solo.
- **Cambios en el programa:** pídeselos a Claude pegándole `vigia.py`, y sustituye el archivo por el que te dé.
- **Pararlo:** **Actions › Vigía de ayudas › «…» › Disable workflow**.
# vigia-ayudas
Plantilla del curso Claude a fondo: vigía de ayudas de Castilla y León que corre solo con GitHub Actions
