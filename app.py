import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import urllib.parse
import html

# 1. Configuración de la página
st.set_page_config(page_title="Portal de Gestión VN", layout="wide", page_icon="🚗")

# 2. Conexión a Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)

# URL Limpia original (Ventas)
url_base = "https://docs.google.com/spreadsheets/d/1-ziHRIEWQZUxFUBGqoweX6PvY6sDgoaXGcueSUd9370/edit#gid=1482583153"

# NUEVA URL (Post Venta)
url_posventa = "https://docs.google.com/spreadsheets/d/1kMzEHI4uuEWdIG7NfjgVkVVqOSw8ga9p_4-1i5ZN5wo/edit#gid=1727842086"

# --- DICCIONARIO DE TELÉFONOS DE LOS ASESORES ---
TELEFONOS_ASESORES = {
    "MARCELO CISNEROS": "5493886868562",
    "OLMOS MARIO": "5493874854123"
}

# Columnas para la pestaña de Hand Over
COLUMNAS_HO = [
    "Marca", "Vendedor", "Cliente", "Teléfono",
    "Chasis", "VIN", "Fecha de Patentamiento", "Patente",
    "Estado Administrativo", "Observacion de la Documentación",
    "Estado", "Fecha de confirmacion de entrega", "ESTADO INTERNO", "Fecha de Hand over"
]

# Columnas exactas solicitadas para la Tabla de Animación (Ventas)
COLUMNAS_ANIMACION = [
    "Canal de Venta",
    "Vendedor",
    "Cliente",
    "Teléfono",
    "E-mail",
    "Encuesta Temprana",
    "Comentario Enc. Temp.",
    "EI - Reco",
    "Comentario de la Encuesta interna",
    "Fecha de invitación Inicial",
    "Primera fecha de recordatorio",
    "Segunda fecha de recordatorio",
    "Fecha de Vencimento Del Trabajo de Campo"
]

try:
    # =========================================================
    # CARGA DE DATOS: VENTAS (Original)
    # =========================================================
    df_raw = conn.read(spreadsheet=url_base)
    df_base = df_raw.dropna(how='all')

    # NORMALIZACIÓN AVANZADA: Limpieza de nombres de columnas
    df_base.columns = [str(c).replace('\n', ' ').replace('\r', ' ').strip() for c in df_base.columns]
    df_base.columns = [" ".join(c.split()) for c in df_base.columns]

    # --- APLICACIÓN DE DATOS (Sin filtros globales) ---
    df = df_base.copy()

    # --- PROCESAMIENTO GLOBAL DE FECHAS ---
    cols_a_fecha = [
        "Fecha de Patentamiento", "Fecha de Hand over", "Fecha de Facturacion",
        "Fecha que el Gestor Retira Doc", "Fecha Disponibilidad Papeles",
        "Fecha de confirmacion de entrega", "Fecha de Pedido de Preparación",
        "Fecha de invitación Inicial", "Primera fecha de recordatorio",
        "Segunda fecha de recordatorio", "Fecha de Vencimento Del Trabajo de Campo"
    ]
    for c in cols_a_fecha:
        if c in df.columns:
            df[c] = pd.to_datetime(df[c].astype(str).str.strip(), dayfirst=True, format="mixed", errors='coerce')

    # --- Auxiliares globales ---
    if "Fecha de Hand over" in df.columns:
        df['TIENE_HO'] = df["Fecha de Hand over"].notna()
    else:
        df['TIENE_HO'] = False
        st.warning("⚠️ No se encontró la columna 'Fecha de Hand over' en la base de datos.")

    if "Fecha de Patentamiento" in df.columns:
        df["Mes_Display"] = df["Fecha de Patentamiento"].dt.strftime('%b %Y')
    else:
        df["Mes_Display"] = "Sin Fecha"

    # Estandarización de ESTADO INTERNO
    col_ei = "ESTADO INTERNO"
    if col_ei in df.columns:
        df[col_ei] = df[col_ei].fillna("SIN ESTADO").astype(str).str.strip()
    else:
        columna_encontrada = [c for c in df.columns if "ESTADO" in c.upper() and "INTERNO" in c.upper()]
        if columna_encontrada:
            col_ei = columna_encontrada[0]
            df[col_ei] = df[col_ei].fillna("SIN ESTADO").astype(str).str.strip()
        else:
            st.error(f"❌ No se detecta la columna ESTADO INTERNO. Columnas disponibles: {list(df.columns)}")
            df[col_ei] = "SIN ESTADO"

    # =========================================================
    # CARGA DE DATOS: POST VENTA (NUEVO)
    # =========================================================
    df_raw_pv = conn.read(spreadsheet=url_posventa, worksheet="1727842086", ttl=0)
    df_pv = df_raw_pv.dropna(how='all').copy()

    # Normalización rápida de columnas para Post Venta
    df_pv.columns = [str(c).replace('\n', ' ').replace('\r', ' ').strip() for c in df_pv.columns]
    df_pv.columns = [" ".join(c.split()) for c in df_pv.columns]

    # --- CREACIÓN DE PESTAÑAS (Ahora son 4) ---
    tab_ho, tab_animacion_v,
