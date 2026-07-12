# GameVerse

GameVerse es una aplicacion web dinamica para administrar videojuegos con operaciones CRUD completas. Esta desarrollada con Python, Flask, SQLite, HTML5, CSS3 y JavaScript, con una interfaz clara, minimalista y responsiva inspirada visualmente en el tema Twenty Twenty-Four de WordPress.

## Funciones

- Mostrar todos los videojuegos.
- Buscar por nombre, desarrollador o descripcion.
- Filtrar por plataforma.
- Filtrar por genero.
- Consultar pagina individual de cada videojuego.
- Agregar videojuegos.
- Editar videojuegos.
- Eliminar videojuegos.
- Base de datos SQLite creada automaticamente.
- Datos de ejemplo incluidos.
- Imagen externa por URL.
- Video incrustado desde YouTube.
- Modo oscuro.
- Boton volver arriba.
- Animaciones al hacer scroll y al pasar el mouse.
- Validacion de formularios.
- Mensajes de exito y error.
- Diseno responsive para PC, laptop, tablet y celular.

## Estructura

```text
gameverse/
  app.py
  requirements.txt
  Procfile
  runtime.txt
  README.md
  ENTREGA_URL.txt
  data/
  static/
    css/
    js/
    favicon.svg
  templates/
```

## Ejecutar localmente

1. Entra a la carpeta del proyecto:

```bash
cd gameverse
```

2. Crea un entorno virtual:

```bash
py -m venv .venv
```

3. Activa el entorno virtual en Windows:

```bash
.venv\Scripts\activate
```

4. Instala dependencias:

```bash
pip install -r requirements.txt
```

5. Ejecuta la aplicacion:

```bash
py app.py
```

6. Abre en el navegador:

```text
http://127.0.0.1:5000
```

La base de datos se crea automaticamente en `data/gameverse.db` si no existe.

## Desplegar en Render

1. Sube la carpeta `gameverse` a un repositorio de GitHub.
2. En Render, crea un nuevo servicio tipo `Web Service`.
3. Conecta el repositorio de GitHub.
4. Usa estos valores:

```text
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
```

5. Asegurate de que Render detecte Python. El archivo `runtime.txt` ya incluye la version sugerida.
6. Despliega el servicio.

Render usara el puerto asignado automaticamente mediante la variable `PORT`.

## Desplegar en Railway

1. Sube la carpeta `gameverse` a GitHub.
2. En Railway, crea un nuevo proyecto desde GitHub.
3. Selecciona el repositorio.
4. Railway instalara las dependencias desde `requirements.txt`.
5. Configura el comando de inicio si Railway lo solicita:

```bash
gunicorn app:app
```

6. Despliega y abre la URL publica generada por Railway.

## Notas

- No usa Bootstrap.
- El CSS esta desarrollado manualmente en `static/css/styles.css`.
- El JavaScript esta separado en `static/js/main.js`.
- Las imagenes y videos se integran mediante URLs externas.
- Para produccion, puedes definir una variable de entorno `SECRET_KEY`.
