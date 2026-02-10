import streamlit as st
import pandas as pd
import plotly.express as px

# ==============================
# CONFIGURACIÓN DE PÁGINA
# ==============================
st.set_page_config(
    page_title="Auditorías de Calidad",
    layout="wide"
)

# ==============================
# CSS PERSONALIZADO
# ==============================
st.markdown("""
<style>
span[data-baseweb="tag"] {
    background-color: #0B3C5D !important;
    color: white !important;
    border-radius: 6px;
    font-weight: 500;
}
span[data-baseweb="tag"] svg {
    fill: white !important;
}
div[data-testid="metric-container"] {
    background-color: #F5F8FA;
    border-radius: 12px;
    padding: 15px;
    border-left: 6px solid #0B3C5D;
}
</style>
""", unsafe_allow_html=True)

# ==============================
# TÍTULO
# ==============================
st.title("📊 AUDITORÍAS DE CALIDAD")

# ==============================
# CARGA DE DATOS
# ==============================
ruta_archivo = r"C:\PROYECTOS_PYTHON\Pages\CONTEO_DIARIO_PYTHON.xlsx"

df = pd.read_excel(
    ruta_archivo,
    sheet_name="DATOS_CIERRE"
)

df = df[df["Total"].fillna(0) > 0]

df["Fecha"] = pd.to_datetime(df["Fecha"])
df["Mes"] = df["Mes"].astype(str)
df["Año"] = df["Año"].astype(str)

orden_meses = [
    "ENE","FEB","MAR","ABR","MAY","JUN",
    "JUL","AGO","SEP","OCT","NOV","DIC"
]

df["Mes"] = pd.Categorical(
    df["Mes"],
    categories=orden_meses,
    ordered=True
)

# ==============================
# 🎛️ FILTROS DINÁMICOS (SIN RESET)
# ==============================
st.sidebar.markdown("## 🎛️ Filtros")

with st.sidebar.expander("🔎 Configurar filtros", expanded=True):

    # -------- AUDITORÍA --------
    auditorias_disp = sorted(df["Auditoria"].unique())

    aud_sel = st.multiselect(
        "🧾 Auditoría",
        options=auditorias_disp,
        default=auditorias_disp,
        placeholder="Selecciona auditorías"
    )

    # -------- RANGO DE FECHAS --------
    fecha_min = df["Fecha"].min()
    fecha_max = df["Fecha"].max()

    rango_fechas = st.slider(
        "📅 Rango de fechas",
        min_value=fecha_min.to_pydatetime(),
        max_value=fecha_max.to_pydatetime(),
        value=(fecha_min.to_pydatetime(), fecha_max.to_pydatetime()),
        format="YYYY-MM-DD"
    )

    # -------- DATAFRAME TEMPORAL --------
    df_temp = df[
        (df["Auditoria"].isin(aud_sel)) &
        (df["Fecha"].between(rango_fechas[0], rango_fechas[1]))
    ]

    # -------- MES --------
    meses_disp = [m for m in orden_meses if m in df_temp["Mes"].unique()]

    mes_sel = st.multiselect(
        "🗓️ Mes",
        options=meses_disp,
        default=meses_disp
    )

    # -------- AÑO --------
    anios_disp = sorted(df_temp["Año"].unique())

    anio_sel = st.multiselect(
        "📆 Año",
        options=anios_disp,
        default=anios_disp
    )

# ==============================
# DATAFRAME FILTRADO FINAL
# ==============================
df_f = df[
    (df["Auditoria"].isin(aud_sel)) &
    (df["Mes"].isin(mes_sel)) &
    (df["Año"].isin(anio_sel)) &
    (df["Fecha"].between(rango_fechas[0], rango_fechas[1]))
]

# ==============================
# KPIs
# ==============================
k1, k2, k3 = st.columns(3)

k1.metric("🧾 Auditorías", df_f["Auditoria"].nunique())
k2.metric("📊 Total General", f"{int(df_f['Total'].sum()):,}".replace(",", "."))
k3.metric("📅 Meses", df_f["Mes"].nunique())

st.divider()

# ==============================
# RANKING POR AUDITORÍA
# ==============================
st.subheader("Ranking de Auditorías")

df_rank = (
    df_f.groupby("Auditoria", as_index=False)["Total"]
    .sum()
    .sort_values("Total", ascending=True)
)

fig_rank = px.bar(
    df_rank,
    x="Total",
    y="Auditoria",
    orientation="h",
    text=df_rank["Total"].apply(lambda x: f"{int(x):,}".replace(",", ".")),
    color_discrete_sequence=["#0B3C5D"],
    template="plotly_white"
)

fig_rank.update_traces(textposition="outside")
fig_rank.update_layout(
    xaxis_title="Total",
    yaxis_title="Auditoría"
)

st.plotly_chart(fig_rank, use_container_width=True)

st.divider()

# ==============================
# TENDENCIA MENSUAL
# ==============================
st.subheader("📈 Tendencia Mensual")

df_tend = (
    df_f.groupby(["Año", "Mes", "Auditoria"], as_index=False)["Total"]
    .sum()
)

df_tend = df_tend[df_tend["Total"] > 0]

df_tend["Periodo"] = (
    df_tend["Año"].astype(str)
    + "-"
    + df_tend["Mes"].astype(str)
)

df_tend = df_tend.sort_values(["Año", "Mes"])

df_tend["Mostrar"] = df_tend["Total"].apply(
    lambda x: f"{x:,.0f}".replace(",", ".")
)

fig_line = px.line(
    df_tend,
    x="Periodo",
    y="Total",
    color="Auditoria",
    markers=True,
    text="Mostrar",
    template="plotly_white"
)

fig_line.update_traces(
    textposition="top center",
    hovertemplate=(
        "<b>%{fullData.name}</b><br>"
        "Periodo: %{x}<br>"
        "Total: %{y:,.0f}"
        "<extra></extra>"
    )
)

fig_line.update_layout(
    xaxis_title="Periodo",
    yaxis_title="Total",
    legend_title="Auditoría",
    yaxis=dict(tickformat=",.0f")
)

st.plotly_chart(fig_line, use_container_width=True)

st.divider()

# ==============================
# TABLA RESUMEN
# ==============================
st.subheader("📋 Auditorías vs Mes")

tabla = pd.pivot_table(
    df_f,
    values="Total",
    index="Auditoria",
    columns="Mes",
    aggfunc="sum",
    fill_value=0
).reset_index()

columnas_validas = [m for m in orden_meses if m in tabla.columns]
tabla = tabla[["Auditoria"] + columnas_validas]

fila_total = pd.DataFrame([{
    "Auditoria": "TOTAL AUDITORÍAS",
    **{m: tabla[m].sum() for m in columnas_validas}
}])

tabla = pd.concat([tabla, fila_total], ignore_index=True)

tabla_style = tabla.style.format(
    {m: lambda x: f"{int(x):,}".replace(",", ".") for m in columnas_validas}
)

st.dataframe(tabla_style, use_container_width=True)
