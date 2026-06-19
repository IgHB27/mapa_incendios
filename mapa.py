import streamlit as st
import pandas as pd
import math
import pydeck as pdk

st.set_page_config(
    page_title="Simulador de Incendios - Biobío",
    layout="wide"
)

# =========================
# DATOS INTERNOS BIOBÍO
# =========================

datos_biobio = {
    "region": "Biobío",
    "plantacion_forestal_ha": 875178.4,
    "bosque_nativo_ha": 597572.7,
    "bosque_mixto_ha": 51635.9,
    "bosques_total_ha": 1524387.0,
    "humedales_ha": 10172.8,
    "superficie_total_ha": 2399067.7
}

# Coordenadas aproximadas de comunas del Biobío
comunas = [
    {"comuna": "Concepción", "lat": -36.82699, "lon": -73.04977},
    {"comuna": "Talcahuano", "lat": -36.72494, "lon": -73.11684},
    {"comuna": "Hualpén", "lat": -36.78747, "lon": -73.10216},
    {"comuna": "Chiguayante", "lat": -36.92560, "lon": -73.02840},
    {"comuna": "San Pedro de la Paz", "lat": -36.84082, "lon": -73.10311},
    {"comuna": "Coronel", "lat": -37.01667, "lon": -73.13333},
    {"comuna": "Lota", "lat": -37.08994, "lon": -73.15770},
    {"comuna": "Penco", "lat": -36.74075, "lon": -72.99528},
    {"comuna": "Tomé", "lat": -36.61756, "lon": -72.95593},
    {"comuna": "Florida", "lat": -36.82000, "lon": -72.67000},
    {"comuna": "Hualqui", "lat": -36.97270, "lon": -72.93680},
    {"comuna": "Santa Juana", "lat": -37.17340, "lon": -72.93740},
    {"comuna": "Arauco", "lat": -37.24630, "lon": -73.31750},
    {"comuna": "Curanilahue", "lat": -37.47750, "lon": -73.34250},
    {"comuna": "Los Álamos", "lat": -37.62520, "lon": -73.46170},
    {"comuna": "Lebu", "lat": -37.60970, "lon": -73.64830},
    {"comuna": "Cañete", "lat": -37.80000, "lon": -73.40000},
    {"comuna": "Contulmo", "lat": -38.00000, "lon": -73.23330},
    {"comuna": "Tirúa", "lat": -38.33330, "lon": -73.50000},
    {"comuna": "Los Ángeles", "lat": -37.46973, "lon": -72.35366},
    {"comuna": "Nacimiento", "lat": -37.50250, "lon": -72.67310},
    {"comuna": "Negrete", "lat": -37.58720, "lon": -72.53080},
    {"comuna": "Laja", "lat": -37.28080, "lon": -72.71110},
    {"comuna": "San Rosendo", "lat": -37.26000, "lon": -72.72000},
    {"comuna": "Cabrero", "lat": -37.03330, "lon": -72.40000},
    {"comuna": "Yumbel", "lat": -37.08330, "lon": -72.56670},
    {"comuna": "Tucapel", "lat": -37.28330, "lon": -71.95000},
    {"comuna": "Antuco", "lat": -37.33000, "lon": -71.68000},
    {"comuna": "Quilleco", "lat": -37.46670, "lon": -71.96670},
    {"comuna": "Santa Bárbara", "lat": -37.66670, "lon": -72.01670},
    {"comuna": "Quilaco", "lat": -37.68000, "lon": -71.98000},
    {"comuna": "Mulchén", "lat": -37.71670, "lon": -72.23330},
    {"comuna": "Alto Biobío", "lat": -37.88000, "lon": -71.60000},
]

# =========================
# FUNCIONES
# =========================

def normalizar(valor, minimo, maximo):
    return max(0, min(100, ((valor - minimo) / (maximo - minimo)) * 100))


def distancia_km(lat1, lon1, lat2, lon2):
    radio_tierra = 6371

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radio_tierra * c


def calcular_combustible(datos):
    plantacion = datos["plantacion_forestal_ha"]
    nativo = datos["bosque_nativo_ha"]
    mixto = datos["bosque_mixto_ha"]
    total = datos["bosques_total_ha"]

    combustible = (
        (plantacion * 1.0)
        + (mixto * 0.8)
        + (nativo * 0.6)
    ) / total * 100

    return round(combustible, 2)


def calcular_indice_general(viento, temperatura, humedad, pendiente):
    viento_norm = normalizar(viento, 0, 100)
    temperatura_norm = normalizar(temperatura, 10, 45)
    pendiente_norm = normalizar(pendiente, 0, 100)
    sequedad = 100 - humedad
    combustible = calcular_combustible(datos_biobio)

    indice = (
        0.30 * viento_norm
        + 0.30 * combustible
        + 0.20 * temperatura_norm
        + 0.10 * sequedad
        + 0.10 * pendiente_norm
    )

    return round(max(0, min(100, indice)), 2)


def clasificar_riesgo(valor):
    if valor < 25:
        return "Bajo"
    elif valor < 50:
        return "Medio"
    elif valor < 75:
        return "Alto"
    else:
        return "Extremo"


def calcular_velocidad_propagacion(indice, viento):
    velocidad_base = 0.5
    efecto_indice = indice / 100 * 4.0
    efecto_viento = viento / 100 * 3.0

    velocidad = velocidad_base + efecto_indice + efecto_viento
    return round(velocidad, 2)


def color_riesgo(probabilidad):
    if probabilidad >= 75:
        return [180, 0, 0, 190]
    elif probabilidad >= 50:
        return [255, 90, 0, 180]
    elif probabilidad >= 25:
        return [255, 190, 0, 170]
    else:
        return [70, 150, 80, 140]


# =========================
# INTERFAZ
# =========================

st.title("🔥 Simulador Educativo de Propagación de Incendios - Biobío")

st.write(
    "Esta aplicación simula la propagación de un incendio desde una comuna de origen "
    "hacia otras comunas de la Región del Biobío. El modelo usa datos forestales internos, "
    "distancia geográfica aproximada y variables ambientales modificables."
)

st.divider()

col1, col2 = st.columns(2)

with col1:
    comuna_origen = st.selectbox(
        "Comuna donde inicia el incendio",
        [c["comuna"] for c in comunas]
    )

    viento = st.slider("Velocidad del viento (km/h)", 0, 100, 35)
    temperatura = st.slider("Temperatura ambiente (°C)", 10, 45, 32)

with col2:
    humedad = st.slider("Humedad relativa (%)", 0, 100, 35)
    pendiente = st.slider("Pendiente / dificultad del terreno", 0, 100, 40)
    tiempo = st.slider("Tiempo de propagación estimado (horas)", 1, 72, 12)

indice_general = calcular_indice_general(
    viento=viento,
    temperatura=temperatura,
    humedad=humedad,
    pendiente=pendiente
)

nivel_general = clasificar_riesgo(indice_general)
velocidad_propagacion = calcular_velocidad_propagacion(indice_general, viento)
alcance_km = round(velocidad_propagacion * tiempo, 2)
combustible = calcular_combustible(datos_biobio)

st.divider()

m1, m2, m3, m4 = st.columns(4)

m1.metric("Índice general", f"{indice_general}/100")
m2.metric("Nivel", nivel_general)
m3.metric("Velocidad estimada", f"{velocidad_propagacion} km/h")
m4.metric("Alcance estimado", f"{alcance_km} km")

st.divider()

# =========================
# CÁLCULO DE PROPAGACIÓN
# =========================

origen = next(c for c in comunas if c["comuna"] == comuna_origen)

resultados = []

for comuna in comunas:
    distancia = distancia_km(
        origen["lat"],
        origen["lon"],
        comuna["lat"],
        comuna["lon"]
    )

    if comuna["comuna"] == comuna_origen:
        probabilidad = 100
    elif alcance_km <= 0:
        probabilidad = 0
    else:
        probabilidad = max(0, 100 - ((distancia / alcance_km) * 100))

    probabilidad = round(min(100, probabilidad), 2)

    if distancia <= alcance_km:
        estado = "Dentro del alcance"
    else:
        estado = "Fuera del alcance"

    resultados.append({
        "Comuna": comuna["comuna"],
        "Latitud": comuna["lat"],
        "Longitud": comuna["lon"],
        "Distancia desde origen (km)": round(distancia, 2),
        "Probabilidad de propagación (%)": probabilidad,
        "Nivel estimado": clasificar_riesgo(probabilidad),
        "Estado": estado
    })

df_resultados = pd.DataFrame(resultados)
df_resultados = df_resultados.sort_values(
    by="Probabilidad de propagación (%)",
    ascending=False
)

# =========================
# MAPA INTERACTIVO
# =========================

st.subheader("🗺️ Mapa interactivo de propagación estimada")

df_mapa = df_resultados.copy()

df_mapa["color"] = df_mapa["Probabilidad de propagación (%)"].apply(color_riesgo)

df_mapa["radio_punto"] = df_mapa["Probabilidad de propagación (%)"].apply(
    lambda x: 2500 + (x * 80)
)

df_origen = pd.DataFrame([{
    "Comuna": comuna_origen,
    "Latitud": origen["lat"],
    "Longitud": origen["lon"],
    "alcance_metros": alcance_km * 1000
}])

capa_alcance = pdk.Layer(
    "ScatterplotLayer",
    data=df_origen,
    get_position="[Longitud, Latitud]",
    get_radius="alcance_metros",
    get_fill_color=[255, 0, 0, 45],
    get_line_color=[255, 0, 0, 180],
    line_width_min_pixels=2,
    pickable=True
)

capa_comunas = pdk.Layer(
    "ScatterplotLayer",
    data=df_mapa,
    get_position="[Longitud, Latitud]",
    get_radius="radio_punto",
    get_fill_color="color",
    pickable=True
)

capa_origen = pdk.Layer(
    "ScatterplotLayer",
    data=df_origen,
    get_position="[Longitud, Latitud]",
    get_radius=6500,
    get_fill_color=[255, 0, 0, 255],
    pickable=True
)

tooltip = {
    "html": """
    <b>Comuna:</b> {Comuna}<br/>
    <b>Probabilidad:</b> {Probabilidad de propagación (%)}%<br/>
    <b>Distancia:</b> {Distancia desde origen (km)} km<br/>
    <b>Estado:</b> {Estado}
    """,
    "style": {
        "backgroundColor": "white",
        "color": "black"
    }
}

vista = pdk.ViewState(
    latitude=origen["lat"],
    longitude=origen["lon"],
    zoom=8,
    pitch=0
)

mapa = pdk.Deck(
    map_style=None,
    initial_view_state=vista,
    layers=[capa_alcance, capa_comunas, capa_origen],
    tooltip=tooltip
)

st.pydeck_chart(mapa, use_container_width=True)

# =========================
# TABLA DE RESULTADOS
# =========================

st.subheader("📍 Propagación estimada entre comunas")

st.dataframe(
    df_resultados[
        [
            "Comuna",
            "Distancia desde origen (km)",
            "Probabilidad de propagación (%)",
            "Nivel estimado",
            "Estado"
        ]
    ],
    use_container_width=True
)

# =========================
# DATOS FORESTALES
# =========================

st.subheader("🌲 Datos forestales usados para el cálculo")

df_datos = pd.DataFrame([
    ["Plantación forestal", datos_biobio["plantacion_forestal_ha"]],
    ["Bosque nativo", datos_biobio["bosque_nativo_ha"]],
    ["Bosque mixto", datos_biobio["bosque_mixto_ha"]],
    ["Bosques total", datos_biobio["bosques_total_ha"]],
    ["Humedales", datos_biobio["humedales_ha"]],
    ["Superficie total regional", datos_biobio["superficie_total_ha"]],
    ["Factor combustible calculado", combustible],
], columns=["Variable", "Valor"])

st.dataframe(df_datos, use_container_width=True)

# =========================
# DESCARGA CSV
# =========================

st.subheader("📄 Descargar resultados")

csv = df_resultados.to_csv(index=False, sep=";", encoding="utf-8-sig")

st.download_button(
    label="Descargar resultados en CSV",
    data=csv,
    file_name="resultados_propagacion_biobio.csv",
    mime="text/csv"
)

# =========================
# INTERPRETACIÓN
# =========================

st.subheader("Interpretación")

st.info(
    f"El incendio se inicia en {comuna_origen}. "
    f"Con las condiciones simuladas, el alcance estimado en {tiempo} horas es de "
    f"{alcance_km} km. Las comunas dentro de ese radio aparecen con mayor probabilidad "
    f"de propagación."
)

st.warning(
    "Este modelo es educativo. No predice incendios reales. "
    "Usa datos forestales regionales, distancia geográfica aproximada y variables simuladas."
)