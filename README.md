# Amigo Secreto de Navidad

## Base de datos
Se usa SQLite: el archivo `sorteo.db` se crea solo, junto a `app.py`.

## Probar en tu computadora (opcional)
    pip install -r requirements.txt
    streamlit run app.py

## Publicar en Streamlit Cloud
1. Sube `app.py` y `requirements.txt` a un repositorio **privado** de GitHub.
2. En https://share.streamlit.io crea una app y elige `app.py`.
3. La contraseña de administrador está en `app.py` (`ADMIN_PASSWORD`).
4. Entra en "Administrador" y pulsa "Realizar sorteo".
5. **Pulsa "Descargar respaldo" y sube `sorteo.db` al repositorio, junto a `app.py`.**
6. Reinicia la app y comprueba que el sorteo sigue ahí. Hazlo antes de avisar a los participantes.

Si repites el sorteo, vuelve a hacer los pasos 5 y 6; si no, un reinicio puede
recuperar el sorteo anterior. El archivo contiene todas las parejas: no lo abras
si participas y no lo publiques.

## Cambiar participantes
Edita `PARTICIPANTES` y `GRUPOS_EXCLUIDOS` en `app.py`.
Después el administrador debe repetir el sorteo.
