import streamlit as st
import asyncio
from playwright.async_api import async_playwright
import nest_asyncio

nest_asyncio.apply()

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

# Selector de medios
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

col1, col2 = st.columns([3, 1])
with col1:
    iniciar = st.button("🔍 Scrapear ahora", type="primary", use_container_width=True)
with col2:
    st.write("")


async def scrape_medio(page, nombre, url, max_t):
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        titulos = await page.evaluate("""() => {
            const selectors = 'h1, h2, h3, .title, .headline, .article-title, .news-title';
            const elements = document.querySelectorAll(selectors);
            return Array.from(elements)
                .map(el => el.innerText.trim())
                .filter(text => text.length > 18);
        }""")
        unicos = list(dict.fromkeys(titulos))[:max_t]
        return nombre, unicos, None
    except Exception as e:
        return nombre, [], str(e)[:120]


async def run_scraping(medios_sel, max_t):
    resultados = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-setuid-sandbox"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        for nombre in medios_sel:
            url = MEDIOS[nombre]
            resultado = await scrape_medio(page, nombre, url, max_t)
            resultados.append(resultado)
        await browser.close()
    return resultados


if iniciar:
    if not seleccionados:
        st.warning("Seleccioná al menos un portal.")
    else:
        st.info(f"Scrapeando {len(seleccionados)} portales... esto puede tardar unos minutos ⏳")
        progress = st.progress(0)
        resultados_contenedor = st.container()

        with st.spinner("Navegando los sitios..."):
            resultados = asyncio.get_event_loop().run_until_complete(
                run_scraping(seleccionados, max_titulares)
            )

        progress.progress(100)
        st.success(f"✅ Listo! Se procesaron {len(seleccionados)} portales.")

        # Mostrar en columnas de a 2
        cols = st.columns(2)
        for i, (nombre, titulos, error) in enumerate(resultados):
            with cols[i % 2]:
                st.markdown(f'<div class="titulo-medio">📌 {nombre}</div>', unsafe_allow_html=True)
                if error:
                    st.markdown(f'<div class="error-box">⚠️ Error: {error}</div>', unsafe_allow_html=True)
                elif titulos:
                    for t in titulos:
                        st.markdown(f'<div class="titular">• {t}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="error-box">Sin titulares detectados</div>', unsafe_allow_html=True)
                st.write("")
