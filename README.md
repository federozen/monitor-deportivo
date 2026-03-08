# ⚽ Monitor de Noticias Deportivas

App de Streamlit que scrapea los principales portales deportivos en tiempo real.

## 📁 Archivos del proyecto

```
├── app.py            ← la app principal
├── requirements.txt  ← librerías necesarias
├── setup.sh          ← instala el navegador Chromium
└── README.md
```

## 🚀 Cómo subir a GitHub y deployar gratis

### Paso 1 – Subir a GitHub
1. Andá a [github.com](https://github.com) e iniciá sesión (o creá una cuenta)
2. Hacé clic en **"New repository"** (botón verde)
3. Ponele un nombre, ej: `monitor-deportivo`
4. Dejá todo por defecto y hacé clic en **"Create repository"**
5. En la siguiente pantalla, hacé clic en **"uploading an existing file"**
6. Arrastrá los 4 archivos (`app.py`, `requirements.txt`, `setup.sh`, `README.md`) a la zona de upload
7. Hacé clic en **"Commit changes"**

### Paso 2 – Deployar en Streamlit Cloud (gratis)
1. Andá a [share.streamlit.io](https://share.streamlit.io)
2. Iniciá sesión con tu cuenta de GitHub
3. Hacé clic en **"New app"**
4. Seleccioná tu repositorio `monitor-deportivo`
5. En **"Main file path"** escribí: `app.py`
6. Hacé clic en **"Deploy!"**

En ~3 minutos tenés tu app online con una URL pública para compartir 🎉

## 🛠️ Cómo usar la app
- Elegí los portales desde el panel izquierdo
- Ajustá cuántos titulares querés ver por medio
- Hacé clic en **"Scrapear ahora"**
- Esperá ~1-2 minutos mientras navega los sitios
