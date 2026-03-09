import streamlit as st
import requests
from bs4 import BeautifulSoup
import concurrent.futures

st.set_page_config(
    page_title="📰 Monitor Deportivo",
    page_icon="⚽",
    layout="wide"
)

st.markdown("""
    <style>
    .titulo-medio {
        font-size: 1.1rem;
        font-weight: 700;
        color: #1a1a2e;
        padding: 6px 12px;
        border-left: 4px solid #e63946;
        margin-bottom: 8px;
        background: #f8f9fa;
        border-radius: 0 6px 6px 0;
    }
    .titular {
        padding: 5px 10px;
        border-bottom: 1px solid #eee;
        font-size: 0.92rem;
        color: #333;
    }
    .error-box {
        color: #999;
        font-size: 0.85rem;
        font-style: italic;
        padding: 4px 10px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("⚽ Monitor de Noticias Deportivas")
st.caption("Scrapea los principales portales deportivos en tiempo real")

MEDIOS = {
    "Olé": "https://www.ole.com.ar/",
    "Clarín Deportes": "https://www.clarin.com/deportes",
    "ESPN": "https://www.espn.com.ar/",
    "Doble Amarilla": "https://www.dobleamarilla.com.ar/",
    "TyC Sports": "https://www.tycsports.com/",
    "Infobae Deportes": "https://www.infobae.com/deportes/",
    "La Nación Deportes": "https://www.lanacion.com.ar/deportes/",
    "TN Deportes": "https://tn.com.ar/deportes/",
    "Cielo Sports": "https://infocielo.com/cielosports",
    "La Capital Ovación": "https://www.lacapital.com.ar/secciones/ovacion.html",
    "Bolavip": "https://bolavip.com/ar",
    "La Voz": "https://www.lavoz.com.ar/deportes/",
    "AS": "https://as.com/",
    "Marca": "https://www.marca.com/",
    "Mundo Deportivo": "https://www.mundodeportivo.com/",
    "Sport": "https://www.sport.es/es/",
    "Globoesporte": "https://ge.globo.com/",
    "La Tercera": "https://www.latercera.com/canal/el-deportivo/",
    "Referí Uruguay": "https://www.elobservador.com.uy/referi",
    "Olé Últimas": "https://www.ole.com.ar/ultimas-noticias",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Accept-Language": "es-AR,es;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

st.sidebar.header("🗂️ Filtros")
todos = st.sidebar.checkbox("Seleccionar todos", value=True)

if todos:
    seleccionados = list(MEDIOS.keys())
else:
    seleccionados = st.sidebar.multiselect(
        "Elegí los portales:",
        options=list(MEDIOS.keys()),
        default=list(MEDIOS.keys())[:5]
    )

max_titulares = st.sidebar.slider("Titulares por medio", min_value=3, max_value=20, value=10)

iniciar = st.button("🔍 Scrapear ahora", type="primary", use_container_width=True)


def scrape_medio(args):
    nombre, url, max_t = args
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding
        soup = BeautifulSoup(resp.text, "html.parser")

        titulos = []
        for tag in soup.find_all(["h1", "h2", "h3"]):
            texto = tag.get_text(separator=" ", strip=True)
            if len(texto) > 18:
                titulos.append(texto)

        for clase in ["title", "headline", "article-title", "news-title", "entry-title"]:
            for el in soup.find_all(class_=lambda c: c and clase in c.lower()):
                texto = el.get_text(separator=" ", strip=True)
                if len(texto) > 18:
                    titulos.append(texto)

        unicos = list(dict.fromkeys(titulos))[:max_t]
        return nombre, unicos, None

    except Exception as e:
        return nombre, [], str(e)[:120]


if iniciar:
    if not seleccionados:
        st.warning("Seleccioná al menos un portal.")
    else:
        st.info(f"Consultando {len(seleccionados)} portales... ⏳")
        args_list = [(nombre, MEDIOS[nombre], max_titulares) for nombre in seleccionados]

        with st.spinner("Descargando noticias..."):
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
                resultados = list(executor.map(scrape_medio, args_list))

        st.success(f"✅ Listo! Se procesaron {len(seleccionados)} portales.")

        cols = st.columns(2)
        for i, (nombre, titulos, error) in enumerate(resultados):
            with cols[i % 2]:
                st.markdown(f'<div class="titulo-medio">📌 {nombre}</div>', unsafe_allow_html=True)
                if error:
                    st.markdown(f'<div class="error-box">⚠️ {error}</div>', unsafe_allow_html=True)
                elif titulos:
                    for t in titulos:
                        st.markdown(f'<div class="titular">• {t}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">Sin titulares detectados</div>', unsafe_allow_html=True)
                st.write("")
