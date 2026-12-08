import os
import sys
import io
import math
from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_JUSTIFY


def get_resource_path(relative_path: str) -> str:
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)


def registrar_fontes_arial():
    """Rexistra Arial en Windows ou Liberation Sans (métrica idéntica a Arial) en Linux/Cloud."""
    win_fonts = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
    linux_fonts = "/usr/share/fonts/truetype/liberation"

    rutas_win = {
        "Arial": os.path.join(win_fonts, "arial.ttf"),
        "Arial-Bold": os.path.join(win_fonts, "arialbd.ttf"),
        "Arial-Italic": os.path.join(win_fonts, "ariali.ttf"),
        "Arial-BoldItalic": os.path.join(win_fonts, "arialbi.ttf"),
    }
    rutas_linux = {
        "Arial": os.path.join(linux_fonts, "LiberationSans-Regular.ttf"),
        "Arial-Bold": os.path.join(linux_fonts, "LiberationSans-Bold.ttf"),
        "Arial-Italic": os.path.join(linux_fonts, "LiberationSans-Italic.ttf"),
        "Arial-BoldItalic": os.path.join(linux_fonts, "LiberationSans-BoldItalic.ttf"),
    }

    rutas = rutas_win if all(os.path.exists(p) for p in rutas_win.values()) else rutas_linux
    if all(os.path.exists(p) for p in rutas.values()):
        for nome, ruta in rutas.items():
            if nome not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont(nome, ruta))
        pdfmetrics.registerFontFamily(
            "Arial",
            normal="Arial",
            bold="Arial-Bold",
            italic="Arial-Italic",
            boldItalic="Arial-BoldItalic"
        )
        return "Arial", "Arial-Bold"
    return "Helvetica", "Helvetica-Bold"


FONT_NORMAL, FONT_BOLD = registrar_fontes_arial()
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Liberation Sans", "DejaVu Sans"]


st.set_page_config(
    page_title="Suite de Enxeñaría de Transformadores",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

CATALOGO_HILOS_IEC = [
    (0.031, 0.20, 0.23, 0.28), (0.049, 0.25, 0.28, 0.44), (0.071, 0.30, 0.33, 0.63),
    (0.096, 0.35, 0.39, 0.86), (0.126, 0.40, 0.44, 1.12), (0.159, 0.45, 0.49, 1.42),
    (0.196, 0.50, 0.55, 1.75), (0.238, 0.55, 0.60, 2.12), (0.283, 0.60, 0.65, 2.52),
    (0.332, 0.65, 0.71, 2.95), (0.385, 0.70, 0.76, 3.43), (0.442, 0.75, 0.81, 3.93),
    (0.503, 0.80, 0.86, 4.48), (0.636, 0.90, 0.97, 5.66), (0.785, 1.00, 1.07, 6.99),
    (0.950, 1.10, 1.18, 8.46), (1.131, 1.20, 1.28, 10.07), (1.327, 1.30, 1.38, 11.81),
    (1.539, 1.40, 1.49, 13.70), (1.767, 1.50, 1.59, 15.73), (2.270, 1.70, 1.80, 20.20),
    (3.142, 2.00, 2.10, 27.96), (4.909, 2.50, 2.61, 43.69), (7.069, 3.00, 3.12, 62.91),
    (8.042, 3.20, 3.33, 71.58), (9.621, 3.50, 3.63, 85.63)
]

CATALOGO_NUCLEOS = [
    ("EI-16x16", "Monofásico EI", "EI-48 (16x16)", 16.0, 16.0, 2.36, 192.0, 96.0, 0.35),
    ("EI-20x20", "Monofásico EI", "EI-60 (20x20)", 20.0, 20.0, 3.68, 300.0, 120.0, 0.65),
    ("EI-20x25", "Monofásico EI", "EI-60L (20x25)", 20.0, 25.0, 4.60, 300.0, 130.0, 0.82),
    ("EI-25x25", "Monofásico EI", "EI-75 (25x25)", 25.0, 25.0, 5.75, 468.8, 150.0, 1.25),
    ("EI-25x30", "Monofásico EI", "EI-75L (25x30)", 25.0, 30.0, 6.90, 468.8, 160.0, 1.50),
    ("EI-30x30", "Monofásico EI", "EI-90 (30x30)", 30.0, 30.0, 8.28, 675.0, 180.0, 2.15),
    ("EI-30x40", "Monofásico EI", "EI-90L (30x40)", 30.0, 40.0, 11.04, 675.0, 200.0, 2.85),
    ("EI-35x35", "Monofásico EI", "EI-105 (35x35)", 35.0, 35.0, 11.27, 918.8, 210.0, 3.40),
    ("EI-35x45", "Monofásico EI", "EI-105L (35x45)", 35.0, 45.0, 14.49, 918.8, 230.0, 4.35),
    ("EI-40x40", "Monofásico EI", "EI-120 (40x40)", 40.0, 40.0, 14.72, 1200.0, 240.0, 5.10),
    ("EI-40x50", "Monofásico EI", "EI-120L (40x50)", 40.0, 50.0, 18.40, 1200.0, 260.0, 6.40),
    ("EI-45x45", "Monofásico EI", "EI-135 (45x45)", 45.0, 45.0, 18.63, 1518.8, 270.0, 7.20),
    ("EI-50x50", "Monofásico EI", "EI-150 (50x50)", 50.0, 50.0, 23.00, 1875.0, 300.0, 9.80),
    ("EI-50x60", "Monofásico EI", "EI-150L (50x60)", 50.0, 60.0, 27.60, 1875.0, 320.0, 11.80),
    ("UI-20x20", "Monofásico UI", "UI-60 (20x20)", 20.0, 20.0, 3.68, 800.0, 115.0, 0.85),
    ("UI-25x25", "Monofásico UI", "UI-75 (25x25)", 25.0, 25.0, 5.75, 1250.0, 142.0, 1.65),
    ("UI-30x30", "Monofásico UI", "UI-90 (30x30)", 30.0, 30.0, 8.28, 1800.0, 170.0, 2.80),
    ("UI-35x35", "Monofásico UI", "UI-105 (35x35)", 35.0, 35.0, 11.27, 2450.0, 198.0, 4.45),
    ("UI-40x40", "Monofásico UI", "UI-120 (40x40)", 40.0, 40.0, 14.72, 3200.0, 225.0, 6.60),
    ("UI-45x45", "Monofásico UI", "UI-135 (45x45)", 45.0, 45.0, 18.63, 4050.0, 252.0, 9.30),
    ("UI-50x50", "Monofásico UI", "UI-150 (50x50)", 50.0, 50.0, 23.00, 5000.0, 280.0, 12.60),
    ("TOR-85x45", "Toroidal", "TOR-50VA (85x45x35)", 20.0, 35.0, 3.80, 1590.4, 125.0, 0.70),
    ("TOR-105x55", "Toroidal", "TOR-120VA (105x55x40)", 25.0, 40.0, 5.70, 2375.8, 148.0, 1.35),
    ("TOR-120x60", "Toroidal", "TOR-250VA (120x60x50)", 30.0, 50.0, 9.03, 2827.4, 180.0, 2.40),
    ("TOR-145x70", "Toroidal", "TOR-500VA (145x70x60)", 37.5, 60.0, 14.25, 3848.5, 220.0, 4.30),
    ("TOR-160x75", "Toroidal", "TOR-750VA (160x75x65)", 42.5, 65.0, 18.53, 4417.9, 245.0, 6.20),
    ("TOR-175x80", "Toroidal", "TOR-1000VA (175x80x70)", 47.5, 70.0, 22.80, 5026.5, 270.0, 8.50),
    ("3UI-20x25", "Trifásico 3UI", "3UI-60 (20x25)", 20.0, 25.0, 4.60, 750.0, 118.0, 2.40),
    ("3UI-25x30", "Trifásico 3UI", "3UI-75 (25x30)", 25.0, 30.0, 6.90, 1116.0, 145.0, 4.50),
    ("3UI-30x35", "Trifásico 3UI", "3UI-90 (30x35)", 30.0, 35.0, 9.66, 1650.0, 172.0, 7.80),
    ("3UI-35x40", "Trifásico 3UI", "3UI-105 (35x40)", 35.0, 40.0, 12.88, 2288.0, 198.0, 12.20),
    ("3UI-40x45", "Trifásico 3UI", "3UI-120 (40x45)", 40.0, 45.0, 16.56, 3000.0, 225.0, 18.00),
    ("3UI-45x50", "Trifásico 3UI", "3UI-135 (45x50)", 45.0, 50.0, 20.70, 3808.0, 252.0, 25.50),
    ("3UI-50x55", "Trifásico 3UI", "3UI-150 (50x55)", 50.0, 55.0, 25.30, 4750.0, 278.0, 34.50),
    ("3UI-55x60", "Trifásico 3UI", "3UI-165 (55x60)", 55.0, 60.0, 30.36, 5796.0, 305.0, 45.00),
    ("3UI-60x70", "Trifásico 3UI", "3UI-180 (60x70)", 60.0, 70.0, 38.64, 6750.0, 342.0, 62.00),
    ("3UI-70x75", "Trifásico 3UI", "3UI-210 (70x75)", 70.0, 75.0, 48.30, 9100.0, 385.0, 84.00)
]

RHO_CU_75C = 0.0217
P_ESP_FE_1T = 1.35
X_DISP_REL = 0.028
def seleccionar_hilo_iec(seccion_teo: float):
    if seccion_teo <= 0:
        return (0.0, 0.0, 0.0, 0.0)
    for hilo in CATALOGO_HILOS_IEC:
        sec_hilo, _, _, _ = hilo
        if sec_hilo >= seccion_teo:
            return hilo
    return CATALOGO_HILOS_IEC[-1]


def seleccionar_nucleo_comercial(topologia: str, sn_teo: float):
    candidatos = [n for n in CATALOGO_NUCLEOS if n[1] == topologia]
    if not candidatos:
        candidatos = CATALOGO_NUCLEOS
    for nuc in candidatos:
        _, _, _, _, _, sn_nuc, _, _, _ = nuc
        if sn_nuc >= sn_teo:
            return nuc
    return candidatos[-1]


def calcular_fase(v_linea: float, s_total: float, es_trifasico: bool, conexion: str):
    if v_linea <= 0 or s_total <= 0:
        return 0.0, 0.0
    if not es_trifasico:
        return v_linea, s_total / v_linea
    if conexion == "Estrela (Y)":
        v_fase = v_linea / math.sqrt(3.0)
        i_fase = s_total / (math.sqrt(3.0) * v_linea)
    else:
        v_fase = v_linea
        i_fase = s_total / (3.0 * v_linea)
    return v_fase, i_fase


def ejecutar_calculo_transformador(params: dict) -> dict:
    modo = params["modo"]
    topologia = params["topologia"]
    es_trifasico = (topologia == "Trifásico 3UI")
    num_columnas = 3 if es_trifasico else 1

    f = params["f"]
    B = params["B"]
    J = params["J"]
    eta_est = params["eta_est"]
    ku_max = params["ku_max"]
    comp_caida = params["comp_caida"]
    con_pri = params["con_pri"] if es_trifasico else "Monofásico"
    con_sec = params["con_sec"] if es_trifasico else "Monofásico"

    s_sec_total = sum(d["S"] for d in params["secundarios"] if d["S"] > 0 and d["V"] > 0)
    s_pri_total = s_sec_total / eta_est if eta_est > 0 else s_sec_total
    s_col = s_sec_total / num_columnas

    if modo == "carrete":
        a = params["a"]
        b = params["b"]
        h = params["h"]
        c = params["c"]
        k_fe = params["k_fe"]

        sn_real = (a * b / 100.0) * k_fe
        aw = h * c
        lmt = 2.0 * (a + b) + math.pi * c
        s_cu_max = 2.22 * f * B * J * ku_max * sn_real * aw * 1e-3 * num_columnas
        s_fe_max = ((sn_real / 1.1) ** 2) * num_columnas
        s_optima = min(s_cu_max, s_fe_max)
        factor_limitante = "Xanela Cobre (S_cu)" if s_cu_max <= s_fe_max else "Núcleo Magnético (S_fe)"
        nucleo_nombre = f"Carrete Personalizado ({a:.0f}x{b:.0f} mm)"
        vol_fe_cm3 = (sn_real * (2 * h + 2 * a + 2 * c) / 10.0) * num_columnas
        peso_fe_kg = max(0.25, vol_fe_cm3 * 0.00765)
        sn_teo = 1.1 * math.sqrt(s_col) if s_col > 0 else 0.0
    else:
        sn_teo = 1.1 * math.sqrt(s_col) if s_col > 0 else 1.0
        nuc = seleccionar_nucleo_comercial(topologia, sn_teo)
        _, _, nucleo_nombre, a, b, sn_real, aw, lmt, peso_fe_kg = nuc
        s_cu_max = 2.22 * f * B * J * ku_max * sn_real * aw * 1e-3 * num_columnas
        s_fe_max = ((sn_real / 1.1) ** 2) * num_columnas
        s_optima = s_sec_total
        factor_limitante = "Deseño por Potencia Asignada"

    nv = 10000.0 / (4.44 * f * B * sn_real) if (f * B * sn_real) > 0 else 0.0
    devanados_res = []
    area_ventana_ocupada_col = 0.0
    metros_totales_bobinado = 0.0
    peso_cu_total = 0.0
    p_cu_nominal_total = 0.0

    vp_linea = params["vp"]
    vp_fase, ip_fase = calcular_fase(vp_linea, s_pri_total, es_trifasico, con_pri)
    sp_teo = ip_fase / J if J > 0 else 0.0
    sec_iec_p, d_des_p, d_esm_p, peso_m_p = seleccionar_hilo_iec(sp_teo)
    espiras_p = round(vp_fase * nv) if vp_fase > 0 else 0
    area_col_p = espiras_p * (math.pi * (d_esm_p / 2.0) ** 2)
    metros_p = espiras_p * (lmt / 1000.0) * num_columnas
    peso_p = metros_p * peso_m_p
    r_fase_p = (RHO_CU_75C * (espiras_p * lmt / 1000.0) / sec_iec_p) if sec_iec_p > 0 else 0.0
    p_cu_p = num_columnas * (ip_fase ** 2) * r_fase_p

    area_ventana_ocupada_col += area_col_p
    metros_totales_bobinado += metros_p
    peso_cu_total += peso_p
    p_cu_nominal_total += p_cu_p

    devanados_res.append({
        "nombre": "Primario Principal", "tipo": "Primario",
        "v_linea": vp_linea, "v_fase": vp_fase, "potencia": s_pri_total,
        "i_fase": ip_fase, "sec_teo": sp_teo, "hilo_d": d_des_p,
        "hilo_esm": d_esm_p, "sec_iec": sec_iec_p, "espiras": espiras_p,
        "area_ventana": area_col_p, "metros": metros_p, "peso_cu": peso_p,
        "r_fase": r_fase_p, "p_cu_nom": p_cu_p
    })

    for sec in params["secundarios"]:
        vs_linea = sec["V"]
        ss_tot = sec["S"]
        nombre_s = sec["nombre"]
        if vs_linea > 0 and ss_tot > 0:
            vs_fase, is_fase = calcular_fase(vs_linea, ss_tot, es_trifasico, con_sec)
            ss_teo = is_fase / J if J > 0 else 0.0
            sec_iec_s, d_des_s, d_esm_s, peso_m_s = seleccionar_hilo_iec(ss_teo)
            espiras_s = round(vs_fase * nv * comp_caida)
            area_col_s = espiras_s * (math.pi * (d_esm_s / 2.0) ** 2)
            metros_s = espiras_s * (lmt / 1000.0) * num_columnas
            peso_s = metros_s * peso_m_s
            r_fase_s = (RHO_CU_75C * (espiras_s * lmt / 1000.0) / sec_iec_s) if sec_iec_s > 0 else 0.0
            p_cu_s = num_columnas * (is_fase ** 2) * r_fase_s
        else:
            vs_fase = is_fase = ss_teo = sec_iec_s = d_des_s = d_esm_s = 0.0
            espiras_s = 0
            area_col_s = metros_s = peso_s = r_fase_s = p_cu_s = 0.0

        area_ventana_ocupada_col += area_col_s
        metros_totales_bobinado += metros_s
        peso_cu_total += peso_s
        p_cu_nominal_total += p_cu_s

        devanados_res.append({
            "nombre": nombre_s, "tipo": "Secundario",
            "v_linea": vs_linea, "v_fase": vs_fase, "potencia": ss_tot,
            "i_fase": is_fase, "sec_teo": ss_teo, "hilo_d": d_des_s,
            "hilo_esm": d_esm_s, "sec_iec": sec_iec_s, "espiras": espiras_s,
            "area_ventana": area_col_s, "metros": metros_s, "peso_cu": peso_s,
            "r_fase": r_fase_s, "p_cu_nom": p_cu_s
        })

    ku_real = (area_ventana_ocupada_col / aw) if aw > 0 else 0.0
    potencia_remanente = s_optima - s_sec_total
    p_fe_total = peso_fe_kg * P_ESP_FE_1T * (B ** 2) * ((f / 50.0) ** 1.3)
    eta_real_100 = (s_sec_total / (s_sec_total + p_fe_total + p_cu_nominal_total) * 100.0) if s_sec_total > 0 else 0.0

    if s_sec_total <= 0:
        estado_diseno = "⚠️ SEN CARGA SECUNDARIA"
        viabilidad_ok = False
    elif ku_real > ku_max:
        estado_diseno = "❌ EXCEDE XANELA (Reducir VA ou subir J)"
        viabilidad_ok = False
    elif modo == "carrete" and potencia_remanente < 0:
        estado_diseno = "⚠️ SUPERA POTENCIA TÉRMICA DO CARRETE"
        viabilidad_ok = False
    else:
        estado_diseno = "✅ DESEÑO ÓPTIMO E VIABLE"
        viabilidad_ok = True

    return {
        "modo": modo, "topologia": topologia, "es_trifasico": es_trifasico,
        "num_columnas": num_columnas, "con_pri": con_pri, "con_sec": con_sec,
        "f": f, "B": B, "J": J, "eta_est": eta_est, "ku_max": ku_max,
        "comp_caida": comp_caida, "nucleo_nombre": nucleo_nombre,
        "a": a, "b": b, "sn_teo": sn_teo, "sn_real": sn_real, "aw": aw,
        "lmt": lmt, "peso_fe_kg": peso_fe_kg, "s_cu_max": s_cu_max,
        "s_fe_max": s_fe_max, "s_optima": s_optima,
        "factor_limitante": factor_limitante, "nv": nv,
        "s_sec_total": s_sec_total, "s_pri_total": s_pri_total, "s_col": s_col,
        "potencia_remanente": potencia_remanente, "ku_real": ku_real,
        "area_ventana_ocupada_col": area_ventana_ocupada_col,
        "metros_totales_bobinado": metros_totales_bobinado,
        "peso_cu_total": peso_cu_total, "p_fe_total": p_fe_total,
        "p_cu_nominal_total": p_cu_nominal_total, "eta_real_100": eta_real_100,
        "estado_diseno": estado_diseno, "viabilidad_ok": viabilidad_ok,
        "devanados": devanados_res
    }
def simular_curvas_carga(res: dict, idx_secundario: int, cos_phi: float, tipo_fp: str):
    cargas_pct = np.arange(25, 105, 5)
    C = cargas_pct / 100.0

    devanados = res["devanados"]
    pri = next(iter(devanados))
    sec = devanados[idx_secundario]

    s_sec_tot = res["s_sec_total"]
    p_fe = res["p_fe_total"]
    p_cu_nom = res["p_cu_nominal_total"]

    if sec["potencia"] > 0 and pri["v_fase"] > 0 and sec["v_fase"] > 0:
        rel_trans = pri["v_fase"] / sec["v_fase"]
        r_eq_sec = sec["r_fase"] + (pri["r_fase"] / (rel_trans ** 2))
        u_rcc_pct = (r_eq_sec * sec["i_fase"] / sec["v_fase"]) * 100.0
        u_xcc_pct = X_DISP_REL * (res["f"] / 50.0) * 100.0
    else:
        u_rcc_pct = 3.5
        u_xcc_pct = 2.8

    sin_phi = math.sqrt(max(0.0, 1.0 - cos_phi ** 2))
    if tipo_fp == "Capacitiva":
        sin_phi = -sin_phi

    rendimientos = []
    regulaciones = []

    for c_val in C:
        p_util = c_val * s_sec_tot * cos_phi
        p_perdidas = p_fe + (c_val ** 2) * p_cu_nom
        eta = (p_util / (p_util + p_perdidas)) * 100.0 if (p_util + p_perdidas) > 0 else 0.0

        du_pct = (
            c_val * (u_rcc_pct * cos_phi + u_xcc_pct * sin_phi)
            + 0.5 * ((c_val * (u_xcc_pct * cos_phi - u_rcc_pct * sin_phi)) ** 2) / 100.0
        )
        rendimientos.append(eta)
        regulaciones.append(du_pct)

    return cargas_pct, np.array(rendimientos), np.array(regulaciones), u_rcc_pct, u_xcc_pct


def generar_grafico_matplotlib(cargas_pct, rendimientos, regulaciones, nombre_sec: str, cos_phi: float, tipo_fp: str):
    plt.style.use("seaborn-v0_8-whitegrid")
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]

    fig, ax1 = plt.subplots(figsize=(9.5, 4.4), dpi=220)

    color_eta = "#0F4C81"
    color_du = "#D9534F"

    ax1.set_xlabel("Índice de Carga do Transformador C (%)", fontsize=10, fontweight="bold", color="#222222")
    ax1.set_ylabel("Rendemento η (%)", fontsize=10, fontweight="bold", color=color_eta)
    l1 = ax1.plot(
        cargas_pct, rendimientos, color=color_eta, marker="o", linewidth=2.3,
        markersize=5, label="Rendemento η (%)"
    )
    ax1.tick_params(axis="y", labelcolor=color_eta, labelsize=9)
    ax1.tick_params(axis="x", labelsize=9)
    ax1.set_xticks(cargas_pct)
    eta_min = max(0, np.min(rendimientos) - 3)
    ax1.set_ylim(eta_min, 100.5)

    ax2 = ax1.twinx()
    ax2.set_ylabel("Regulación / Caída de Tensión ΔU (%)", fontsize=10, fontweight="bold", color=color_du)
    l2 = ax2.plot(
        cargas_pct, regulaciones, color=color_du, marker="s", linestyle="--", linewidth=2.1,
        markersize=5, label="Caída de Tensión ΔU (%)"
    )
    ax2.tick_params(axis="y", labelcolor=color_du, labelsize=9)
    ax2.grid(False)

    idx_max = int(np.argmax(rendimientos))
    ax1.annotate(
        f"η máx: {rendimientos[idx_max]:.2f}% (C={cargas_pct[idx_max]}%)",
        xy=(cargas_pct[idx_max], rendimientos[idx_max]),
        xytext=(
            cargas_pct[idx_max] - 18 if cargas_pct[idx_max] > 60 else cargas_pct[idx_max] + 4,
            rendimientos[idx_max] - 1.8
        ),
        arrowprops=dict(arrowstyle="->", color=color_eta, lw=1.0),
        fontsize=8.5, fontweight="bold", color=color_eta,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=color_eta, alpha=0.9)
    )

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc="lower right", frameon=True, facecolor="white", framealpha=0.92, fontsize=9)

    plt.title(
        f"Curvas de Comportamento en Carga — {nombre_sec} | cos φ = {cos_phi:.2f} (Carga {tipo_fp})",
        fontsize=11, fontweight="bold", color="#1A1A1A", pad=12
    )
    fig.tight_layout()
    return fig

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_footer(num_pages)
            super().showPage()
        super().save()

    def draw_page_footer(self, page_count: int):
        page_num = self._pageNumber
        if page_num >= 2:
            self.saveState()
            ancho_a4, _ = A4
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.setLineWidth(0.6)
            self.line(18 * mm, 16 * mm, ancho_a4 - 18 * mm, 16 * mm)

            self.setFont(FONT_NORMAL, 9)
            self.setFillColor(colors.HexColor("#444444"))
            texto_pag = f"páx {page_num} de {page_count}"
            self.drawRightString(ancho_a4 - 18 * mm, 11 * mm, texto_pag)
            self.drawString(18 * mm, 11 * mm, "Memoria de Cálculo Xustificativo — Deseño de Transformadores")
            self.restoreState()
def generar_informe_pdf(
    titulo_proyecto: str, autor_proyecto: str, res: dict, fig_grafico,
    nombre_sec_sim: str, cos_phi: float, tipo_fp: str, u_rcc_pct: float, u_xcc_pct: float
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=20 * mm, bottomMargin=22 * mm
    )

    styles = getSampleStyleSheet()
    estilo_h1 = ParagraphStyle(
        "H1Custom", parent=styles["Heading1"], fontName=FONT_BOLD,
        fontSize=13, textColor=colors.HexColor("#0F4C81"), spaceBefore=10, spaceAfter=6
    )
    estilo_h2 = ParagraphStyle(
        "H2Custom", parent=styles["Heading2"], fontName=FONT_BOLD,
        fontSize=10.5, textColor=colors.HexColor("#1F2937"), spaceBefore=8, spaceAfter=4
    )
    estilo_normal = ParagraphStyle(
        "NormalCustom", parent=styles["Normal"], fontName=FONT_NORMAL,
        fontSize=9.2, leading=13, textColor=colors.HexColor("#222222"), alignment=TA_JUSTIFY
    )
    estilo_formula = ParagraphStyle(
        "FormulaCustom", parent=styles["Normal"], fontName=FONT_BOLD,
        fontSize=8.8, leading=12, textColor=colors.HexColor("#0B3954"),
        backColor=colors.HexColor("#F1F5F9"), borderPadding=5, spaceBefore=3, spaceAfter=5
    )

    elementos = []
    logo_path = get_resource_path("logo.png")

    if os.path.exists(logo_path):
        img_logo = RLImage(logo_path, width=52 * mm, height=22 * mm, kind="proportional")
        img_logo.hAlign = "CENTER"
        elementos.append(img_logo)
    else:
        elementos.append(Spacer(1, 22 * mm))

    elementos.append(Spacer(1, 82 * mm))
    estilo_portada_titulo = ParagraphStyle(
        "PortadaTitulo", parent=styles["Title"], fontName=FONT_BOLD,
        fontSize=20, leading=26, alignment=TA_CENTER, textColor=colors.HexColor("#0F4C81")
    )
    titulo_limpio = (titulo_proyecto.strip() or "MEMORIA DE CÁLCULO DE TRANSFORMADOR").upper()
    elementos.append(Paragraph(titulo_limpio, estilo_portada_titulo))

    elementos.append(Spacer(1, 92 * mm))
    estilo_portada_autor = ParagraphStyle(
        "PortadaAutor", parent=styles["Normal"], fontName=FONT_BOLD,
        fontSize=11, leading=15, alignment=TA_RIGHT, textColor=colors.HexColor("#111827")
    )
    autor_limpio = autor_proyecto.strip() or "Máquinas Eléctricas"
    elementos.append(Paragraph(f"Autor: {autor_limpio}<br/>Data: {datetime.now().strftime('%d/%m/%Y')}", estilo_portada_autor))
    elementos.append(PageBreak())

    elementos.append(Paragraph("1. DATOS DE PARTIDA E RESULTADOS FINAIS DO DESEÑO", estilo_h1))
    elementos.append(Paragraph(
        f"Dimensionamento electromagnético e verificación térmica de transformador <b>{res['topologia']}</b> "
        f"en modo <b>{'Optimización desde Carrete' if res['modo']=='carrete' else 'Deseño desde Potencia'}</b>.",
        estilo_normal
    ))
    elementos.append(Spacer(1, 4 * mm))

    datos_resumen = [
        ["PARÁMETRO DE ENTRADA", "VALOR", "RESULTADO DE DESEÑO", "VALOR"],
        ["Topoloxía / Sistema", res["topologia"], "Núcleo / Carrete Seleccionado", res["nucleo_nombre"]],
        ["Conexión Pri. / Sec.", f"{res['con_pri']} / {res['con_sec']}", "Sección Neta Magnética (Sn)", f"{res['sn_real']:.2f} cm²"],
        ["Frecuencia de Rede (f)", f"{res['f']:.1f} Hz", "Espiras por Voltio de Fase (N/V)", f"{res['nv']:.4f} esp/V"],
        ["Indución Magnética (B)", f"{res['B']:.2f} T", "Potencia Aparente Primario (S_pri)", f"{res['s_pri_total']:.2f} VA"],
        ["Densidade de Corrente (J)", f"{res['J']:.2f} A/mm²", "Potencia Total Secundarios (S_sec)", f"{res['s_sec_total']:.2f} VA"],
        ["Recheo Máximo (Ku_max)", f"{res['ku_max']*100:.1f} %", "Factor Recheo Real Ocupado", f"{res['ku_real']*100:.2f} %"],
        ["Compensación Caída", f"{res['comp_caida']:.2f}", "Peso Total Cobre Esmaltado", f"{res['peso_cu_total']:.1f} g"],
        ["Rendemento Est. Inicial", f"{res['eta_est']*100:.1f} %", "Rendemento Real Plena Carga", f"{res['eta_real_100']:.2f} %"],
        ["Espira Media (LMT)", f"{res['lmt']:.1f} mm", "Estado de Viabilidade", res["estado_diseno"]]
    ]
    tabla_resumen = Table(datos_resumen, colWidths=[50 * mm, 35 * mm, 52 * mm, 37 * mm])
    tabla_resumen.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F4C81")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), FONT_NORMAL),
        ("FONTNAME", (2, 1), (2, -1), FONT_BOLD),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (1, 1), (1, -1), "RIGHT"),
        ("ALIGN", (3, 1), (3, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elementos.append(tabla_resumen)
    elementos.append(Spacer(1, 5 * mm))

    elementos.append(Paragraph("2. CADRO DE BOBINADOS E CONDUTORES NORMALIZADOS IEC", estilo_h1))
    datos_bob = [[
        "Enrolado", "V Liña\n(V)", "V Fase\n(V)", "Potencia\n(VA)",
        "I Fase\n(A)", "Fío IEC\n(Ø mm)", "Espiras\n/ Col", "Área Xan.\n(mm²)", "Peso Cu\n(g)"
    ]]
    for d in res["devanados"]:
        if d["potencia"] > 0:
            datos_bob.append([
                d["nombre"], f"{d['v_linea']:.1f}", f"{d['v_fase']:.1f}", f"{d['potencia']:.1f}",
                f"{d['i_fase']:.2f}", f"{d['hilo_d']:.2f} ({d['sec_iec']:.3f}mm²)",
                f"{d['espiras']}", f"{d['area_ventana']:.1f}", f"{d['peso_cu']:.1f}"
            ])
    tabla_bob = Table(datos_bob, colWidths=[34*mm, 15*mm, 15*mm, 17*mm, 15*mm, 28*mm, 15*mm, 18*mm, 17*mm])
    tabla_bob.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), FONT_NORMAL),
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elementos.append(tabla_bob)
    elementos.append(Spacer(1, 6 * mm))

    elementos.append(Paragraph("3. MEMORIA DE CÁLCULO XUSTIFICATIVO (ECUACIÓNS APLICADAS)", estilo_h1))
    elementos.append(Paragraph("3.1. Dimensionamento do Circuíto Magnético e Espiras por Voltio", estilo_h2))
    if res["modo"] == "carrete":
        elementos.append(Paragraph(
            f"Sn = (a · b / 100) · Kfe = {res['sn_real']:.2f} cm²  |  LMT = 2·(a + b) + π·c = {res['lmt']:.2f} mm",
            estilo_formula
        ))
    else:
        elementos.append(Paragraph(
            f"Sn_teo = 1.1 · √(S_col) = 1.1 · √({res['s_col']:.2f}) = {res['sn_teo']:.2f} cm²  →  "
            f"Núcleo: {res['nucleo_nombre']} (Sn_real = {res['sn_real']:.2f} cm²)",
            estilo_formula
        ))
    elementos.append(Paragraph(
        f"N/V = 10⁴ / (4.44 · f · B · Sn) = 10000 / (4.44 · {res['f']:.1f} · {res['B']:.2f} · {res['sn_real']:.2f}) = "
        f"{res['nv']:.4f} esp/V",
        estilo_formula
    ))

    elementos.append(Paragraph("3.2. Cálculo de Correntes, Seccións de Cobre e Factor de Recheo", estilo_h2))
    pri = next(iter(res["devanados"]))
    elementos.append(Paragraph(
        f"S_pri = S_sec / η_est = {res['s_sec_total']:.2f} / {res['eta_est']:.2f} = {res['s_pri_total']:.2f} VA  |  "
        f"S_teo = I_fase / J\n"
        f"N_pri = round(V_fase_pri · N/V) = {pri['espiras']} esp  |  N_sec = round(V_fase_sec · N/V · {res['comp_caida']:.2f})\n"
        f"Ku_real = Σ(N_k · π · (Ø_esm_k / 2)²) / Aw = {res['area_ventana_ocupada_col']:.2f} / {res['aw']:.1f} = "
        f"{res['ku_real']*100:.2f} % (Máx: {res['ku_max']*100:.1f} %)",
        estilo_formula
    ))

    elementos.append(Paragraph("3.3. Perdas Enerxéticas, Rendemento e Regulación de Tensión (Kapp)", estilo_h2))
    elementos.append(Paragraph(
        f"P_fe = m_fe · P_esp(1T) · B² · (f/50)^1.3 = {res['peso_fe_kg']:.2f} · {P_ESP_FE_1T} · {res['B']:.2f}² · ({res['f']:.0f}/50)^1.3 = {res['p_fe_total']:.2f} W\n"
        f"P_cu_nom = Σ (N_col · I_fase_k² · R_fase_k) = {res['p_cu_nominal_total']:.2f} W  (ρ_Cu75°C = {RHO_CU_75C} Ω·mm²/m)\n"
        f"η(C) = [C · S_sec · cos φ] / [C · S_sec · cos φ + P_fe + C² · P_cu_nom]  →  η(100%) = {res['eta_real_100']:.2f} %\n"
        f"ΔU(%) = C · (u_Rcc · cos φ ± u_Xcc · sen φ) + [C · (u_Xcc · cos φ ∓ u_Rcc · sen φ)]² / 200  "
        f"[u_Rcc={u_rcc_pct:.2f}%, u_Xcc={u_xcc_pct:.2f}%]",
        estilo_formula
    ))

    elementos.append(Spacer(1, 3 * mm))
    elementos.append(Paragraph("4. SIMULACIÓN DE COMPORTAMENTO EN CARGA (25% A 100%)", estilo_h1))
    img_buf = io.BytesIO()
    fig_grafico.savefig(img_buf, format="png", dpi=240, bbox_inches="tight")
    img_buf.seek(0)
    rl_chart = RLImage(img_buf, width=172 * mm, height=80 * mm, kind="proportional")
    rl_chart.hAlign = "CENTER"
    elementos.append(rl_chart)

    doc.build(elementos, canvasmaker=NumberedCanvas)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes

st.markdown("""
<style>
    html, body, .stApp, .stMarkdown, .stTextInput, .stNumberInput,
    .stSelectbox, .stRadio, .stSlider, .stButton, .stDownloadButton, [data-testid="stMetric"],
    [data-testid="stSidebar"], h1, h2, h3, h4, p, label, table {
        font-family: Arial, Helvetica, sans-serif !important;
    }
    span:not([data-testid="stIconMaterial"]):not([class*="material"]) {
        font-family: Arial, Helvetica, sans-serif !important;
    }
    .block-container { padding-top: 1.4rem; padding-bottom: 2rem; }
    div[data-testid="stMetric"] {
        background-color: #F8FAFC; border: 1px solid #E2E8F0;
        border-radius: 8px; padding: 12px 16px;
    }
    .logo-placeholder {
        border: 1px dashed #94A3B8; border-radius: 8px; padding: 10px 14px;
        text-align: center; color: #64748B; font-size: 0.85rem; background-color: #F8FAFC;
    }
</style>
""", unsafe_allow_html=True)


logo_file = get_resource_path("logo.png")
col_logo, col_title = st.columns([1.2, 4.8], vertical_alignment="center")
with col_logo:
    if os.path.exists(logo_file):
        st.image(logo_file, use_container_width=True)
    else:
        st.markdown('<div class="logo-placeholder">⚡ LOGO CORPORATIVO<br><small>(logo.png)</small></div>', unsafe_allow_html=True)
with col_title:
    st.title("Enxeñaría e Simulación de Transformadores")
    st.caption("Dimensionamento electromagnético multi-secundario, verificación térmica e memoria técnica xustificativa")

st.divider()

with st.sidebar:
    if os.path.exists(logo_file):
        st.image(logo_file, width=160)
        st.markdown("---")

    st.header("1. Modo e Topoloxía")
    modo_seleccion = st.radio("Metodoloxía de Cálculo", ["Deseño desde Potencia", "Optimización desde Carrete"], index=0)
    modo_clave = "potencia" if modo_seleccion == "Deseño desde Potencia" else "carrete"

    if modo_clave == "potencia":
        topologia = st.selectbox("Topoloxía do Núcleo", ["Trifásico 3UI", "Monofásico EI", "Monofásico UI", "Toroidal"], index=0)
    else:
        topologia = st.selectbox("Topoloxía do Carrete", ["Monofásico EI", "Monofásico UI", "Trifásico 3UI"], index=0)

    es_trif = (topologia == "Trifásico 3UI")
    if es_trif:
        c_con1, c_con2 = st.columns(2)
        with c_con1:
            con_pri = st.selectbox("Conexión Pri.", ["Triángulo (D)", "Estrela (Y)"], index=0)
        with c_con2:
            con_sec = st.selectbox("Conexión Sec.", ["Estrela (Y)", "Triángulo (D)"], index=0)
    else:
        con_pri = "Monofásico"
        con_sec = "Monofásico"

    a_val, b_val, h_val, c_val, kfe_val = 30.0, 35.0, 45.0, 15.0, 0.92
    if modo_clave == "carrete":
        st.header("2. Dimensións do Carrete")
        cg1, cg2 = st.columns(2)
        with cg1:
            a_val = st.number_input("Ancho a (mm)", 5.0, 200.0, 30.0, 1.0)
            h_val = st.number_input("Alto Xanela h (mm)", 10.0, 300.0, 45.0, 1.0)
        with cg2:
            b_val = st.number_input("Apilado b (mm)", 5.0, 200.0, 35.0, 1.0)
            c_val = st.number_input("Ancho Xanela c (mm)", 5.0, 150.0, 15.0, 1.0)
        kfe_val = st.number_input("Factor Apilamento (Kfe)", 0.75, 0.98, 0.92, 0.01)

    st.header("3. Parámetros Electromagnéticos")
    ce1, ce2 = st.columns(2)
    with ce1:
        vp_val = st.number_input("Tensión Pri. (V)", 12.0, 36000.0, 400.0 if es_trif else 230.0, 10.0)
        b_mag = st.number_input("Indución B (T)", 0.5, 1.8, 1.15, 0.05)
        eta_est = st.number_input("Rendemento Est.", 0.60, 0.99, 0.92 if es_trif else 0.90, 0.01)
    with ce2:
        f_red = st.number_input("Frecuencia (Hz)", 40.0, 400.0, 50.0, 10.0)
        j_curr = st.number_input("Densidade J (A/mm²)", 1.0, 8.0, 3.2 if es_trif else 3.5, 0.1)
        ku_max = st.number_input("Recheo Máx (Ku)", 0.20, 0.70, 0.45 if es_trif else 0.42, 0.01)

    comp_caida = st.number_input("Compensación Caída", 1.00, 1.15, 1.04 if modo_clave == "potencia" else 1.00, 0.01)

    st.header("4. Devañados Secundarios")
    default_secs = [
        ("Secundario 1 (Forza)", 230.0 if es_trif else 24.0, 1500.0 if es_trif else 100.0),
        ("Secundario 2 (Manobra)", 24.0 if es_trif else 12.0, 300.0 if es_trif else 36.0),
        ("Secundario 3 (Auxiliar 1)", 0.0, 0.0),
        ("Secundario 4 (Auxiliar 2)", 0.0, 0.0),
    ]
    secundarios_input = []
    for idx_s, (def_name, def_v, def_s) in enumerate(default_secs, start=1):
        with st.expander(f"Devañado Secundario {idx_s}", expanded=(idx_s <= 2)):
            nom_s = st.text_input("Etiqueta", value=def_name, key=f"nom_s_{idx_s}")
            cs1, cs2 = st.columns(2)
            with cs1:
                v_s = st.number_input("Tensión (V)", 0.0, 10000.0, def_v, 1.0, key=f"v_s_{idx_s}")
            with cs2:
                s_s = st.number_input("Potencia (VA)", 0.0, 100000.0, def_s, 10.0, key=f"s_s_{idx_s}")
            secundarios_input.append({"nombre": nom_s, "V": v_s, "S": s_s})

resultados = ejecutar_calculo_transformador({
    "modo": modo_clave, "topologia": topologia, "con_pri": con_pri, "con_sec": con_sec,
    "a": a_val, "b": b_val, "h": h_val, "c": c_val, "k_fe": kfe_val, "vp": vp_val,
    "f": f_red, "B": b_mag, "J": j_curr, "eta_est": eta_est, "ku_max": ku_max,
    "comp_caida": comp_caida, "secundarios": secundarios_input
})

if resultados["viabilidad_ok"]:
    st.success(f"**Estado do Deseño:** {resultados['estado_diseno']} — Núcleo asignado: **{resultados['nucleo_nombre']}**")
else:
    st.error(f"**Estado do Deseño:** {resultados['estado_diseno']} — Núcleo avaliado: **{resultados['nucleo_nombre']}**")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Potencia Total Secundarios", f"{resultados['s_sec_total']:.1f} VA", f"Primario: {resultados['s_pri_total']:.1f} VA")
m2.metric("Núcleo / Carrete Óptimo", resultados["nucleo_nombre"], f"Sn Neta: {resultados['sn_real']:.2f} cm²")
m3.metric("Factor Recheo Xanela", f"{resultados['ku_real']*100:.1f} %", f"Máx permitido: {resultados['ku_max']*100:.0f} %",
          delta_color="normal" if resultados["ku_real"] <= resultados["ku_max"] else "inverse")
m4.metric("Rendemento Plena Carga", f"{resultados['eta_real_100']:.2f} %", f"Perdas: {resultados['p_fe_total'] + resultados['p_cu_nominal_total']:.1f} W")

m5, m6, m7, m8 = st.columns(4)
m5.metric("Relación Espiras / Voltio", f"{resultados['nv']:.3f} esp/V", f"LMT: {resultados['lmt']:.1f} mm")
m6.metric("Peso Total Cobre", f"{resultados['peso_cu_total']:.1f} g", f"Lonxitude: {resultados['metros_totales_bobinado']:.1f} m")
m7.metric("Perdas Ferro / Cobre", f"{resultados['p_fe_total']:.1f} W / {resultados['p_cu_nominal_total']:.1f} W", "Baleiro / Nominal")
if modo_clave == "carrete":
    m8.metric("Capacidade Máx. Carrete", f"{resultados['s_optima']:.1f} VA", f"Remanente: {resultados['potencia_remanente']:.1f} VA")
else:
    m8.metric("Potencia por Columna", f"{resultados['s_col']:.1f} VA", f"{resultados['num_columnas']} columna(s)")

st.markdown("### Resumo Executivo de Devañados")
filas_tabla_web = [
    {
        "Devañado": d["nombre"], "Tensión Liña (V)": round(d["v_linea"], 1),
        "Tensión Fase (V)": round(d["v_fase"], 1), "Potencia (VA)": round(d["potencia"], 1),
        "Corrente Fase (A)": round(d["i_fase"], 2), "Fío IEC Ø (mm)": d["hilo_d"],
        "Espiras / Col": int(d["espiras"]), "Área Xanela (mm²)": round(d["area_ventana"], 1),
        "Peso Cobre (g)": round(d["peso_cu"], 1)
    }
    for d in resultados["devanados"] if d["potencia"] > 0
]
if filas_tabla_web:
    st.dataframe(pd.DataFrame(filas_tabla_web), use_container_width=True, hide_index=True)

st.divider()
st.subheader("Simulador Interactivo de Comportamento en Carga (25% – 100%)")

opciones_sec = [
    (i, d["nombre"]) for i, d in enumerate(resultados["devanados"])
    if d["tipo"] == "Secundario" and d["potencia"] > 0
]

if opciones_sec:
    ctrl1, ctrl2, ctrl3 = st.columns([2.2, 2.2, 1.4])
    with ctrl1:
        sec_seleccionado = st.selectbox("Devañado Secundario a Analizar", options=opciones_sec, format_func=lambda x: x[1])
    with ctrl2:
        cos_phi_sim = st.slider("Factor de Potencia da Carga (cos φ)", 0.60, 1.00, 0.85, 0.01)
    with ctrl3:
        tipo_fp_sim = st.selectbox("Natureza da Carga", ["Inductivo", "Capacitivo"], index=0)

    idx_sec_elegido, nombre_sec_elegido = sec_seleccionado
    cargas_pct, rendimientos, regulaciones, u_rcc, u_xcc = simular_curvas_carga(
        resultados, idx_sec_elegido, cos_phi_sim, tipo_fp_sim
    )
    fig_sim = generar_grafico_matplotlib(cargas_pct, rendimientos, regulaciones, nombre_sec_elegido, cos_phi_sim, tipo_fp_sim)
    st.pyplot(fig_sim, use_container_width=True)

    csim1, csim2, csim3 = st.columns(3)
    csim1.metric("Rendemento ao 100% Carga", f"{rendimientos[-1]:.2f} %", f"cos φ = {cos_phi_sim:.2f} ({tipo_fp_sim})")
    csim2.metric("Caída de Tensión ao 100% (ΔU)", f"{regulaciones[-1]:.2f} %", f"En {nombre_sec_elegido}")
    csim3.metric("Rendemento Óptimo en Curva", f"{np.max(rendimientos):.2f} %", f"Ao {cargas_pct[int(np.argmax(rendimientos))]}% de carga")
else:
    st.warning("Introduce polo menos un devañado secundario con tensión e potencia maiores que cero.")
    fig_sim = None
    nombre_sec_elegido = "N/D"
    cos_phi_sim, tipo_fp_sim, u_rcc, u_xcc = 0.85, "Inductivo", 0.0, 0.0

st.divider()
st.subheader("Xeración de Memoria de Cálculo Xustificativo (PDF)")
cpdf1, cpdf2 = st.columns(2)
with cpdf1:
    titulo_pdf = st.text_input("Título do Proxecto", "DESEÑO E CÁLCULO ELECTROMAGNÉTICO DE TRANSFORMADOR MULTI-SECUNDARIO")
with cpdf2:
    autor_pdf = st.text_input("Nome do Autor", "Departamento de Enxeñaría Eléctrica")

if fig_sim is not None:
    pdf_data = generar_informe_pdf(
        titulo_pdf, autor_pdf, resultados, fig_sim, nombre_sec_elegido, cos_phi_sim, tipo_fp_sim, u_rcc, u_xcc
    )
    st.download_button(
        label="📄 Descargar Memoria de Cálculo Xustificativo (PDF)",
        data=pdf_data,
        file_name=f"Memoria_Calculo_Transformador_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True
    )