import os
import sys
import io
import math
from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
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
    page_title="Cálculos Elementais e Ensaios de Transformadores",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

def resolver_calculadora_elemental(sistema: str, sn: float, u1: float, u2: float, i1: float, i2: float, m: float) -> dict:
    """Completa parámetros nominais coñecidos (valores > 0) e detecta datos insuficientes ou inconexos."""
    k = math.sqrt(3.0) if sistema == "Trifásico" else 1.0
    v = {"sn": sn, "u1": u1, "u2": u2, "i1": i1, "i2": i2, "m": m}
    pasos = []

    for _ in range(5):
        if v["sn"] == 0 and v["u1"] > 0 and v["i1"] > 0:
            v["sn"] = k * v["u1"] * v["i1"]
            pasos.append(f"Sn = {'√3 · ' if k > 1 else ''}U1N · I1N = {v['sn']:.2f} VA")
        if v["sn"] == 0 and v["u2"] > 0 and v["i2"] > 0:
            v["sn"] = k * v["u2"] * v["i2"]
            pasos.append(f"Sn = {'√3 · ' if k > 1 else ''}U2N · I2N = {v['sn']:.2f} VA")
        if v["u1"] == 0 and v["sn"] > 0 and v["i1"] > 0:
            v["u1"] = v["sn"] / (k * v["i1"])
            pasos.append(f"U1N = Sn / ({'√3 · ' if k > 1 else ''}I1N) = {v['u1']:.2f} V")
        if v["u1"] == 0 and v["u2"] > 0 and v["m"] > 0:
            v["u1"] = v["u2"] * v["m"]
            pasos.append(f"U1N = U2N · m = {v['u1']:.2f} V")
        if v["u2"] == 0 and v["sn"] > 0 and v["i2"] > 0:
            v["u2"] = v["sn"] / (k * v["i2"])
            pasos.append(f"U2N = Sn / ({'√3 · ' if k > 1 else ''}I2N) = {v['u2']:.2f} V")
        if v["u2"] == 0 and v["u1"] > 0 and v["m"] > 0:
            v["u2"] = v["u1"] / v["m"]
            pasos.append(f"U2N = U1N / m = {v['u2']:.2f} V")
        if v["i1"] == 0 and v["sn"] > 0 and v["u1"] > 0:
            v["i1"] = v["sn"] / (k * v["u1"])
            pasos.append(f"I1N = Sn / ({'√3 · ' if k > 1 else ''}U1N) = {v['i1']:.3f} A")
        if v["i1"] == 0 and v["i2"] > 0 and v["m"] > 0:
            v["i1"] = v["i2"] / v["m"]
            pasos.append(f"I1N = I2N / m = {v['i1']:.3f} A")
        if v["i2"] == 0 and v["sn"] > 0 and v["u2"] > 0:
            v["i2"] = v["sn"] / (k * v["u2"])
            pasos.append(f"I2N = Sn / ({'√3 · ' if k > 1 else ''}U2N) = {v['i2']:.3f} A")
        if v["i2"] == 0 and v["i1"] > 0 and v["m"] > 0:
            v["i2"] = v["i1"] * v["m"]
            pasos.append(f"I2N = I1N · m = {v['i2']:.3f} A")
        if v["m"] == 0 and v["u1"] > 0 and v["u2"] > 0:
            v["m"] = v["u1"] / v["u2"]
            pasos.append(f"m = U1N / U2N = {v['m']:.4f}")
        if v["m"] == 0 and v["i2"] > 0 and v["i1"] > 0:
            v["m"] = v["i2"] / v["i1"]
            pasos.append(f"m = I2N / I1N = {v['m']:.4f}")

    # Verificación de coherencia / datos inconexos (tolerancia 2%)
    erros = []
    if v["sn"] > 0 and v["u1"] > 0 and v["i1"] > 0:
        if abs(v["sn"] - k * v["u1"] * v["i1"]) / v["sn"] > 0.02:
            erros.append("Incoherencia entre Sn, U1N e I1N.")
    if v["sn"] > 0 and v["u2"] > 0 and v["i2"] > 0:
        if abs(v["sn"] - k * v["u2"] * v["i2"]) / v["sn"] > 0.02:
            erros.append("Incoherencia entre Sn, U2N e I2N.")
    if v["u1"] > 0 and v["u2"] > 0 and v["m"] > 0:
        if abs(v["m"] - (v["u1"] / v["u2"])) / v["m"] > 0.02:
            erros.append("Incoherencia entre U1N, U2N e a relación m.")

    incompletos = [nome for nome, val in v.items() if val <= 0]
    if erros:
        estado = "inconexo"
        mensaxe = "❌ DATOS INCONEXOS: " + " | ".join(erros)
    elif incompletos:
        estado = "insuficiente"
        mensaxe = "⚠️ DATOS INSUFICIENTES: Introduce polo menos dous parámetros independentes (ex: Sn e U1N, ou U1N, U2N e I2N) para completar o resto."
    else:
        estado = "ok"
        mensaxe = "✅ CÁLCULO COMPLETO E COHERENTE: Todos os parámetros nominais foron determinados."

    return {"valores": v, "estado": estado, "mensaxe": mensaxe, "pasos": pasos}
def calcular_ensaios(p: dict) -> dict:
    sistema = p["sistema"]
    es_trif = (sistema == "Trifásico")
    k_sis = math.sqrt(3.0) if es_trif else 1.0
    sn, u1n, u2n = p["sn"], p["u1n"], p["u2n"]

    m = u1n / u2n if u2n > 0 else 1.0
    i1n = sn / (k_sis * u1n) if u1n > 0 else 0.0
    i2n = sn / (k_sis * u2n) if u2n > 0 else 0.0

    # Ensaio de Baleiro
    u0, i0, p0 = p["u0"], p["i0"], p["p0"]
    u0_fase = u0 / k_sis
    i0_pct = (i0 / i1n * 100.0) if i1n > 0 else 0.0
    cos_phi0 = min(1.0, p0 / (k_sis * u0 * i0)) if (u0 > 0 and i0 > 0) else 0.0
    sin_phi0 = math.sqrt(max(0.0, 1.0 - cos_phi0 ** 2))
    ife = i0 * cos_phi0
    imu = i0 * sin_phi0
    r_fe = (u0_fase / ife) if ife > 0 else 0.0
    x_mu = (u0_fase / imu) if imu > 0 else 0.0

    # Ensaio de Curtocircuíto
    ucc_v, icc, pcc = p["ucc_v"], p["icc"], p["pcc"]
    ucc_pct = (ucc_v / u1n * 100.0) if u1n > 0 else 0.0
    cos_phicc = min(1.0, pcc / (k_sis * ucc_v * icc)) if (ucc_v > 0 and icc > 0) else 0.0
    sin_phicc = math.sqrt(max(0.0, 1.0 - cos_phicc ** 2))
    urcc_pct = ucc_pct * cos_phicc
    uxcc_pct = ucc_pct * sin_phicc
    ucc_fase = ucc_v / k_sis
    zcc = (ucc_fase / icc) if icc > 0 else 0.0
    rcc = zcc * cos_phicc
    xcc = zcc * sin_phicc
    pcu_nom = pcc * ((i1n / icc) ** 2) if icc > 0 else pcc

    # Polaridade
    u1_pol, u2_pol, u3_medida = p["u1_pol"], p["u2_pol"], p["u3_medida"]
    es_sustractiva = abs(u3_medida - abs(u1_pol - u2_pol)) <= abs(u3_medida - (u1_pol + u2_pol))
    tipo_polaridade = "Substractiva (Bornes homólogos aliñados)" if es_sustractiva else "Aditiva (Bornes homólogos cruzados)"

    return {
        "sistema": sistema, "es_trif": es_trif, "tipo_ensaio": p["tipo_ensaio"],
        "f": p["f"], "sn": sn, "u1n": u1n, "u2n": u2n, "m": m, "i1n": i1n, "i2n": i2n,
        "u0": u0, "i0": i0, "p0": p0, "i0_pct": i0_pct, "cos_phi0": cos_phi0,
        "r_fe": r_fe, "x_mu": x_mu, "ucc_v": ucc_v, "icc": icc, "pcc": pcc,
        "ucc_pct": ucc_pct, "urcc_pct": urcc_pct, "uxcc_pct": uxcc_pct,
        "cos_phicc": cos_phicc, "zcc": zcc, "rcc": rcc, "xcc": xcc, "pcu_nom": pcu_nom,
        "u1_pol": u1_pol, "u2_pol": u2_pol, "u3_medida": u3_medida,
        "es_sustractiva": es_sustractiva, "tipo_polaridade": tipo_polaridade,
        "grupo_con": p["grupo_con"] if es_trif else "",
        "indice_hor": p["indice_hor"] if es_trif else 0
    }

def debuxar_bobinas_base(ax, es_trif: bool):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8)
    ax.axis("off")
    ax.add_patch(patches.Rectangle((4.65, 1.8), 0.25, 4.4, facecolor="#64748B", edgecolor="#1E293B"))
    ax.add_patch(patches.Rectangle((5.10, 1.8), 0.25, 4.4, facecolor="#64748B", edgecolor="#1E293B"))
    for y_pos in [2.4, 3.2, 4.0, 4.8]:
        ax.add_patch(patches.Arc((3.8, y_pos + 0.4), 1.1, 0.8, angle=0, theta1=90, theta2=270, lw=2.2, color="#0F4C81"))
        ax.add_patch(patches.Arc((6.2, y_pos + 0.4), 1.1, 0.8, angle=0, theta1=270, theta2=90, lw=2.2, color="#D9534F"))
    ax.plot([2.2, 3.8], [5.6, 5.6], color="#0F4C81", lw=2.0)
    ax.plot([2.2, 3.8], [2.4, 2.4], color="#0F4C81", lw=2.0)
    ax.plot([6.2, 7.8], [5.6, 5.6], color="#D9534F", lw=2.0)
    ax.plot([6.2, 7.8], [2.4, 2.4], color="#D9534F", lw=2.0)
    ax.text(1.75, 5.55, "A", fontsize=10, fontweight="bold", color="#0F4C81")
    ax.text(1.75, 2.35, "X" if not es_trif else "B/C", fontsize=9.5, fontweight="bold", color="#0F4C81")
    ax.text(8.05, 5.55, "a", fontsize=10, fontweight="bold", color="#D9534F")
    ax.text(8.05, 2.35, "x" if not es_trif else "b/c", fontsize=9.5, fontweight="bold", color="#D9534F")

def xerar_esquemas_ensaio(res: dict):
    """Xera 2 paneis: (1) Esquema de conexión do ensaio seleccionado e (2) Esquema final de bornes/fasores."""
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4), dpi=220)

    tipo = res["tipo_ensaio"]
    es_trif = res["es_trif"]
    etq_red = "Rede 3~ (L1-L2-L3)" if es_trif else "Rede 1~ (U1)"

    # PANEL 1: ESQUEMA DE CONEXIÓN SEGUNDO O ENSAIO SELECCIONADO
    debuxar_bobinas_base(ax1, es_trif)
    if tipo == "Ensaio de Polaridade":
        ax1.set_title("Esquema de Conexión: Ensaio de Polaridade", fontsize=10, fontweight="bold", pad=8)
        ax1.plot([2.2, 7.8], [6.4, 6.4], color="#111827", lw=1.5, ls="--")
        ax1.plot([2.2, 2.2], [5.6, 6.4], color="#111827", lw=1.5, ls="--")
        ax1.plot([7.8, 7.8], [5.6, 6.4], color="#111827", lw=1.5, ls="--")
        ax1.text(5.0, 6.65, "Ponte entre bornes superiores", ha="center", fontsize=8.5, fontweight="bold")
        ax1.plot([2.2, 2.2], [1.3, 2.4], color="#111827", lw=1.4)
        ax1.plot([7.8, 7.8], [1.3, 2.4], color="#111827", lw=1.4)
        ax1.plot([2.2, 4.35], [1.3, 1.3], color="#111827", lw=1.4)
        ax1.plot([5.65, 7.8], [1.3, 1.3], color="#111827", lw=1.4)
        ax1.add_patch(patches.Circle((5.0, 1.3), 0.55, facecolor="#FEF3C7", edgecolor="#B45309", lw=1.8))
        ax1.text(5.0, 1.3, f"V3\n{res['u3_medida']:.0f}V", ha="center", va="center", fontsize=8, fontweight="bold")
        ax1.text(0.8, 4.0, f"Fonte\nU1={res['u1_pol']:.0f}V", ha="center", fontsize=8, fontweight="bold", color="#0F4C81")
    elif tipo == "Ensaio de Baleiro":
        ax1.set_title(f"Esquema de Conexión: Ensaio de Baleiro ({res['sistema']})", fontsize=10, fontweight="bold", pad=8)
        ax1.add_patch(patches.Circle((1.1, 5.6), 0.42, facecolor="#DBEAFE", edgecolor="#0F4C81", lw=1.6))
        ax1.text(1.1, 5.6, "A", ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax1.add_patch(patches.Rectangle((1.65, 6.1), 0.9, 0.65, facecolor="#DCFCE7", edgecolor="#15803D", lw=1.6))
        ax1.text(2.1, 6.42, "W", ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax1.add_patch(patches.Circle((2.9, 4.0), 0.42, facecolor="#FEF3C7", edgecolor="#B45309", lw=1.6))
        ax1.text(2.9, 4.0, "V0", ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax1.plot([2.9, 2.9], [2.4, 3.58], color="#B45309", lw=1.2)
        ax1.plot([2.9, 2.9], [4.42, 5.6], color="#B45309", lw=1.2)
        ax1.text(0.8, 3.8, f"{etq_red}\nU0={res['u0']:.0f}V", ha="center", fontsize=8, fontweight="bold", color="#0F4C81")
        ax1.text(8.5, 4.0, "Secundario\nABERTO\n(I2 = 0)", ha="center", fontsize=8.5, fontweight="bold", color="#DC2626",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec="#DC2626"))
    else:
        ax1.set_title(f"Esquema de Conexión: Curtocircuíto ({res['sistema']})", fontsize=10, fontweight="bold", pad=8)
        ax1.add_patch(patches.Circle((1.1, 5.6), 0.42, facecolor="#DBEAFE", edgecolor="#0F4C81", lw=1.6))
        ax1.text(1.1, 5.6, "A", ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax1.add_patch(patches.Rectangle((1.65, 6.1), 0.9, 0.65, facecolor="#DCFCE7", edgecolor="#15803D", lw=1.6))
        ax1.text(2.1, 6.42, "W", ha="center", va="center", fontsize=8.5, fontweight="bold")
        ax1.plot([7.8, 8.7], [5.6, 5.6], color="#DC2626", lw=2.4)
        ax1.plot([7.8, 8.7], [2.4, 2.4], color="#DC2626", lw=2.4)
        ax1.plot([8.7, 8.7], [2.4, 5.6], color="#DC2626", lw=2.6)
        ax1.text(9.35, 4.0, "CURTO\n(U2=0)", ha="center", fontsize=8, fontweight="bold", color="#DC2626")
        ax1.text(0.8, 3.8, f"Regulador\nUcc={res['ucc_v']:.1f}V", ha="center", fontsize=8, fontweight="bold", color="#0F4C81")

    # PANEL 2: ESQUEMA FINAL DE TERMINAIS HOMÓLOGOS (1~) OU DIAGRAMA FASORIAL (3~)
    if not es_trif:
        debuxar_bobinas_base(ax2, False)
        ax2.set_title("Esquema Final de Bornes Homólogos (Monofásico)", fontsize=10, fontweight="bold", pad=8)
        ax2.scatter([2.2], [5.6], color="#0F4C81", s=70, zorder=5)
        ax2.text(1.5, 5.55, "A •", fontsize=11, fontweight="bold", color="#0F4C81")
        if res["es_sustractiva"]:
            ax2.scatter([7.8], [5.6], color="#D9534F", s=70, zorder=5)
            ax2.text(8.1, 5.55, "• a", fontsize=11, fontweight="bold", color="#D9534F")
            subt = "POLARIDADE SUBSTRACTIVA (Bornes homólogos aliñados)"
        else:
            ax2.scatter([7.8], [2.4], color="#D9534F", s=70, zorder=5)
            ax2.text(8.1, 2.35, "• a", fontsize=11, fontweight="bold", color="#D9534F")
            subt = "POLARIDADE ADITIVA (Bornes homólogos cruzados)"
        ax2.text(5.0, 0.4, subt, ha="center", fontsize=8.5, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#0F4C81"))
    else:
        ax2.set_xlim(-1.45, 1.45)
        ax2.set_ylim(-1.45, 1.45)
        ax2.set_aspect("equal")
        ax2.axis("off")
        idx_h = res["indice_hor"]
        ax2.set_title(f"Diagrama Fasorial Trifásico — Grupo {res['grupo_con']}{idx_h}", fontsize=10, fontweight="bold", pad=8)
        ax2.add_patch(patches.Circle((0, 0), 1.15, fill=False, edgecolor="#CBD5E1", lw=1.3, ls="--"))
        for hora in range(12):
            ang_h = math.radians(90 - hora * 30)
            ax2.text(1.30 * math.cos(ang_h), 1.30 * math.sin(ang_h), str(12 if hora == 0 else hora),
                     ha="center", va="center", fontsize=8.5, fontweight="bold", color="#475569")
        ax2.annotate("", xy=(0, 1.05), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#0F4C81", lw=2.8))
        ax2.text(0.08, 0.92, "U_AB (12h)", fontsize=8.5, fontweight="bold", color="#0F4C81")
        ang_sec = math.radians(90 - idx_h * 30)
        xs, ys = 0.85 * math.cos(ang_sec), 0.85 * math.sin(ang_sec)
        ax2.annotate("", xy=(xs, ys), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#D9534F", lw=2.6))
        ax2.text(xs * 1.12, ys * 1.12, f"U_ab ({idx_h}h)", fontsize=8.5, fontweight="bold", color="#D9534F")

    fig.tight_layout()
    return fig
def xerar_todos_esquemas_pdf(res: dict):
    """Xera lámina completa 2x2 con TODOS os esquemas de ensaio e o esquema final para o PDF."""
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(10.4, 8.2), dpi=220)

    es_trif = res["es_trif"]
    etq_red = "Rede 3~ (L1-L2-L3)" if es_trif else "Rede 1~ (U1)"

    # 1. Esquema Ensaio de Polaridade
    debuxar_bobinas_base(ax1, es_trif)
    ax1.set_title("1. Esquema de Conexión: Ensaio de Polaridade", fontsize=9.8, fontweight="bold", pad=6)
    ax1.plot([2.2, 7.8], [6.4, 6.4], color="#111827", lw=1.4, ls="--")
    ax1.plot([2.2, 2.2], [5.6, 6.4], color="#111827", lw=1.4, ls="--")
    ax1.plot([7.8, 7.8], [5.6, 6.4], color="#111827", lw=1.4, ls="--")
    ax1.text(5.0, 6.65, "Ponte entre bornes superiores", ha="center", fontsize=8, fontweight="bold")
    ax1.plot([2.2, 2.2], [1.3, 2.4], color="#111827", lw=1.3)
    ax1.plot([7.8, 7.8], [1.3, 2.4], color="#111827", lw=1.3)
    ax1.plot([2.2, 4.35], [1.3, 1.3], color="#111827", lw=1.3)
    ax1.plot([5.65, 7.8], [1.3, 1.3], color="#111827", lw=1.3)
    ax1.add_patch(patches.Circle((5.0, 1.3), 0.55, facecolor="#FEF3C7", edgecolor="#B45309", lw=1.6))
    ax1.text(5.0, 1.3, f"V3\n{res['u3_medida']:.0f}V", ha="center", va="center", fontsize=7.8, fontweight="bold")
    ax1.text(0.8, 4.0, f"Fonte\nU1={res['u1_pol']:.0f}V", ha="center", fontsize=8, fontweight="bold", color="#0F4C81")

    # 2. Esquema Ensaio de Baleiro
    debuxar_bobinas_base(ax2, es_trif)
    ax2.set_title(f"2. Esquema de Conexión: Ensaio de Baleiro ({res['sistema']})", fontsize=9.8, fontweight="bold", pad=6)
    ax2.add_patch(patches.Circle((1.1, 5.6), 0.42, facecolor="#DBEAFE", edgecolor="#0F4C81", lw=1.5))
    ax2.text(1.1, 5.6, "A", ha="center", va="center", fontsize=8, fontweight="bold")
    ax2.add_patch(patches.Rectangle((1.65, 6.1), 0.9, 0.65, facecolor="#DCFCE7", edgecolor="#15803D", lw=1.5))
    ax2.text(2.1, 6.42, "W", ha="center", va="center", fontsize=8, fontweight="bold")
    ax2.add_patch(patches.Circle((2.9, 4.0), 0.42, facecolor="#FEF3C7", edgecolor="#B45309", lw=1.5))
    ax2.text(2.9, 4.0, "V0", ha="center", va="center", fontsize=8, fontweight="bold")
    ax2.plot([2.9, 2.9], [2.4, 3.58], color="#B45309", lw=1.2)
    ax2.plot([2.9, 2.9], [4.42, 5.6], color="#B45309", lw=1.2)
    ax2.text(0.8, 3.8, f"{etq_red}\nU0={res['u0']:.0f}V", ha="center", fontsize=8, fontweight="bold", color="#0F4C81")
    ax2.text(8.5, 4.0, "Secundario\nABERTO\n(I2 = 0)", ha="center", fontsize=8, fontweight="bold", color="#DC2626",
             bbox=dict(boxstyle="round,pad=0.25", fc="#FEF2F2", ec="#DC2626"))

    # 3. Esquema Ensaio de Curtocircuíto
    debuxar_bobinas_base(ax3, es_trif)
    ax3.set_title(f"3. Esquema de Conexión: Curtocircuíto ({res['sistema']})", fontsize=9.8, fontweight="bold", pad=6)
    ax3.add_patch(patches.Circle((1.1, 5.6), 0.42, facecolor="#DBEAFE", edgecolor="#0F4C81", lw=1.5))
    ax3.text(1.1, 5.6, "A", ha="center", va="center", fontsize=8, fontweight="bold")
    ax3.add_patch(patches.Rectangle((1.65, 6.1), 0.9, 0.65, facecolor="#DCFCE7", edgecolor="#15803D", lw=1.5))
    ax3.text(2.1, 6.42, "W", ha="center", va="center", fontsize=8, fontweight="bold")
    ax3.plot([7.8, 8.7], [5.6, 5.6], color="#DC2626", lw=2.3)
    ax3.plot([7.8, 8.7], [2.4, 2.4], color="#DC2626", lw=2.3)
    ax3.plot([8.7, 8.7], [2.4, 5.6], color="#DC2626", lw=2.5)
    ax3.text(9.35, 4.0, "CURTO\n(U2=0)", ha="center", fontsize=7.8, fontweight="bold", color="#DC2626")
    ax3.text(0.8, 3.8, f"Regulador\nUcc={res['ucc_v']:.1f}V", ha="center", fontsize=8, fontweight="bold", color="#0F4C81")

    # 4. Esquema Final: Bornes Homólogos (1~) ou Diagrama Fasorial (3~)
    if not es_trif:
        debuxar_bobinas_base(ax4, False)
        ax4.set_title("4. Esquema Final de Bornes Homólogos (Monofásico)", fontsize=9.8, fontweight="bold", pad=6)
        ax4.scatter([2.2], [5.6], color="#0F4C81", s=65, zorder=5)
        ax4.text(1.5, 5.55, "A •", fontsize=10.5, fontweight="bold", color="#0F4C81")
        if res["es_sustractiva"]:
            ax4.scatter([7.8], [5.6], color="#D9534F", s=65, zorder=5)
            ax4.text(8.1, 5.55, "• a", fontsize=10.5, fontweight="bold", color="#D9534F")
            subt = "POLARIDADE SUBSTRACTIVA (Bornes aliñados)"
        else:
            ax4.scatter([7.8], [2.4], color="#D9534F", s=65, zorder=5)
            ax4.text(8.1, 2.35, "• a", fontsize=10.5, fontweight="bold", color="#D9534F")
            subt = "POLARIDADE ADITIVA (Bornes cruzados)"
        ax4.text(5.0, 0.4, subt, ha="center", fontsize=8, fontweight="bold",
                 bbox=dict(boxstyle="round,pad=0.25", fc="#EFF6FF", ec="#0F4C81"))
    else:
        ax4.set_xlim(-1.45, 1.45)
        ax4.set_ylim(-1.45, 1.45)
        ax4.set_aspect("equal")
        ax4.axis("off")
        idx_h = res["indice_hor"]
        ax4.set_title(f"4. Diagrama Fasorial Trifásico — Grupo {res['grupo_con']}{idx_h}", fontsize=9.8, fontweight="bold", pad=6)
        ax4.add_patch(patches.Circle((0, 0), 1.15, fill=False, edgecolor="#CBD5E1", lw=1.3, ls="--"))
        for hora in range(12):
            ang_h = math.radians(90 - hora * 30)
            ax4.text(1.30 * math.cos(ang_h), 1.30 * math.sin(ang_h), str(12 if hora == 0 else hora),
                     ha="center", va="center", fontsize=8, fontweight="bold", color="#475569")
        ax4.annotate("", xy=(0, 1.05), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#0F4C81", lw=2.6))
        ax4.text(0.08, 0.92, "U_AB (12h)", fontsize=8, fontweight="bold", color="#0F4C81")
        ang_sec = math.radians(90 - idx_h * 30)
        xs, ys = 0.85 * math.cos(ang_sec), 0.85 * math.sin(ang_sec)
        ax4.annotate("", xy=(xs, ys), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="#D9534F", lw=2.4))
        ax4.text(xs * 1.12, ys * 1.12, f"U_ab ({idx_h}h)", fontsize=8, fontweight="bold", color="#D9534F")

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
            self.drawRightString(ancho_a4 - 18 * mm, 11 * mm, f"páx {page_num} de {page_count}")
            self.drawString(18 * mm, 11 * mm, "Memoria de Cálculos Elementais e Ensaios de Transformadores")
            self.restoreState()

def generar_informe_pdf(titulo_proyecto: str, autor_proyecto: str, res: dict, calc_elem: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=20 * mm, bottomMargin=22 * mm
    )
    styles = getSampleStyleSheet()
    estilo_h1 = ParagraphStyle("H1C", parent=styles["Heading1"], fontName=FONT_BOLD, fontSize=12.5, textColor=colors.HexColor("#0F4C81"), spaceBefore=10, spaceAfter=5)
    estilo_h2 = ParagraphStyle("H2C", parent=styles["Heading2"], fontName=FONT_BOLD, fontSize=10, textColor=colors.HexColor("#1F2937"), spaceBefore=7, spaceAfter=3)
    estilo_normal = ParagraphStyle("NC", parent=styles["Normal"], fontName=FONT_NORMAL, fontSize=9.2, leading=13, alignment=TA_JUSTIFY)
    estilo_formula = ParagraphStyle("FC", parent=styles["Normal"], fontName=FONT_BOLD, fontSize=8.6, leading=12, textColor=colors.HexColor("#0B3954"), backColor=colors.HexColor("#F1F5F9"), borderPadding=5, spaceBefore=3, spaceAfter=5)

    elementos = []
    logo_path = get_resource_path("logo.png")
    if os.path.exists(logo_path):
        img_logo = RLImage(logo_path, width=52 * mm, height=22 * mm, kind="proportional")
        img_logo.hAlign = "CENTER"
        elementos.append(img_logo)
    else:
        elementos.append(Spacer(1, 22 * mm))

    elementos.append(Spacer(1, 82 * mm))
    estilo_titulo = ParagraphStyle("PT", parent=styles["Title"], fontName=FONT_BOLD, fontSize=20, leading=26, alignment=TA_CENTER, textColor=colors.HexColor("#0F4C81"))
    elementos.append(Paragraph((titulo_proyecto.strip() or "MEMORIA DE ENSAIOS DE TRANSFORMADORES").upper(), estilo_titulo))

    elementos.append(Spacer(1, 92 * mm))
    estilo_autor = ParagraphStyle("PA", parent=styles["Normal"], fontName=FONT_BOLD, fontSize=11, leading=15, alignment=TA_RIGHT, textColor=colors.HexColor("#111827"))
    elementos.append(Paragraph(f"Autor: {autor_proyecto.strip() or 'Máquinas Eléctricas'}<br/>Data: {datetime.now().strftime('%d/%m/%Y')}", estilo_autor))
    elementos.append(PageBreak())

    elementos.append(Paragraph("1. DATOS DE PARTIDA E RESULTADOS DE TODOS OS ENSAIOS", estilo_h1))
    fila_sis = f"Trifásico ({res['grupo_con']}{res['indice_hor']})" if res["es_trif"] else "Monofásico"
    tabla_datos = [
        ["ENSAIO / PARÁMETRO", "DATO MEDIDO", "RESULTADO OBTIDO", "VALOR"],
        ["Sistema Eléctrico", fila_sis, "Relación Transformación (m)", f"{res['m']:.4f}"],
        ["Potencia / Frecuencia", f"{res['sn']:.0f} VA / {res['f']:.0f} Hz", "Correntes Nominais (I1N / I2N)", f"{res['i1n']:.2f} A / {res['i2n']:.2f} A"],
        ["Tensións Nominais", f"{res['u1n']:.0f} V / {res['u2n']:.0f} V", "Polaridade Determinada", "Substractiva" if res["es_sustractiva"] else "Aditiva"],
        ["Polaridade (U1 / U2 / U3)", f"{res['u1_pol']:.0f}V / {res['u2_pol']:.0f}V / {res['u3_medida']:.0f}V", "Bornes Homólogos", "Aliñados (A-a)" if res["es_sustractiva"] else "Cruzados (A-x)"],
        ["Baleiro (U0 / I0 / P0)", f"{res['u0']:.1f} V / {res['i0']:.2f} A / {res['p0']:.1f} W", "Perdas Ferro (P_Fe) / I0%", f"{res['p0']:.1f} W / {res['i0_pct']:.2f} %"],
        ["Factor Pot. Baleiro", f"cos φ0 = {res['cos_phi0']:.3f}", "Rama Paralelo (R_Fe / X_μ)", f"{res['r_fe']:.1f} Ω / {res['x_mu']:.1f} Ω"],
        ["Curtocircuíto (Ucc / Icc)", f"{res['ucc_v']:.1f} V / {res['icc']:.2f} A", "Tensión Curtocircuíto (ucc%)", f"{res['ucc_pct']:.2f} % (uR={res['urcc_pct']:.2f}%, uX={res['uxcc_pct']:.2f}%)"],
        ["Potencia Curtocircuíto", f"{res['pcc']:.1f} W", "Impedancia Equiv. (Rcc / Xcc)", f"{res['rcc']:.3f} Ω / {res['xcc']:.3f} Ω"]
    ]
    t = Table(tabla_datos, colWidths=[44 * mm, 42 * mm, 48 * mm, 40 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F4C81")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
        ("FONTNAME", (0, 1), (-1, -1), FONT_NORMAL),
        ("FONTNAME", (2, 1), (2, -1), FONT_BOLD),
        ("FONTSIZE", (0, 0), (-1, -1), 8.0),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elementos.append(t)
    elementos.append(Spacer(1, 5 * mm))

    elementos.append(Paragraph("2. MEMORIA DE CÁLCULO XUSTIFICATIVO", estilo_h1))
    vc = calc_elem["valores"]
    elementos.append(Paragraph("2.1. Calculadora Elemental de Parámetros Nominais", estilo_h2))
    elementos.append(Paragraph(
        f"Estado: {calc_elem['mensaxe']}\n"
        f"Sn = {vc['sn']:.2f} VA  |  U1N = {vc['u1']:.2f} V  |  U2N = {vc['u2']:.2f} V  |  "
        f"I1N = {vc['i1']:.2f} A  |  I2N = {vc['i2']:.2f} A  |  m = {vc['m']:.4f}",
        estilo_formula
    ))
    elementos.append(Paragraph("2.2. Ensaio de Polaridade e Relación de Transformación", estilo_h2))
    elementos.append(Paragraph(
        f"m = U1N / U2N = {res['u1n']:.1f} / {res['u2n']:.1f} = {res['m']:.4f}  |  "
        f"I1N = {res['i1n']:.2f} A  |  I2N = {res['i2n']:.2f} A\n"
        f"Ensaio Polaridade: U1={res['u1_pol']:.1f} V, U2={res['u2_pol']:.1f} V, U3_medida={res['u3_medida']:.1f} V → {res['tipo_polaridade']}",
        estilo_formula
    ))
    elementos.append(Paragraph("2.3. Ensaio de Baleiro (Circuíto Aberto)", estilo_h2))
    elementos.append(Paragraph(
        f"P_Fe = P0 = {res['p0']:.2f} W  |  I0(%) = (I0 / I1N) · 100 = {res['i0_pct']:.2f} %\n"
        f"cos φ0 = P0 / (k · U0 · I0) = {res['cos_phi0']:.3f}  |  R_Fe = U0_fase / I_Fe = {res['r_fe']:.2f} Ω  |  X_μ = U0_fase / I_μ = {res['x_mu']:.2f} Ω",
        estilo_formula
    ))
    elementos.append(Paragraph("2.4. Ensaio de Curtocircuíto", estilo_h2))
    elementos.append(Paragraph(
        f"ucc(%) = (Ucc / U1N) · 100 = ({res['ucc_v']:.2f} / {res['u1n']:.1f}) · 100 = {res['ucc_pct']:.2f} %\n"
        f"Zcc = Ucc_fase / Icc = {res['zcc']:.3f} Ω  |  Rcc = Zcc · cos φcc = {res['rcc']:.3f} Ω  |  Xcc = Zcc · sen φcc = {res['xcc']:.3f} Ω",
        estilo_formula
    ))

    elementos.append(PageBreak())
    titulo_graf_pdf = "3. ESQUEMAS COMPLETOS DE ENSAIOS E TERMINAIS HOMÓLOGOS" if not res["es_trif"] else "3. ESQUEMAS COMPLETOS DE ENSAIOS E DIAGRAMA FASORIAL"
    elementos.append(Paragraph(titulo_graf_pdf, estilo_h1))
    fig_todos = xerar_todos_esquemas_pdf(res)
    img_buf = io.BytesIO()
    fig_todos.savefig(img_buf, format="png", dpi=240, bbox_inches="tight")
    plt.close(fig_todos)
    img_buf.seek(0)
    rl_chart = RLImage(img_buf, width=174 * mm, height=138 * mm, kind="proportional")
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
    st.title("Cálculos Elementais e Ensaios de Transformadores")
    st.caption("Calculadora de parámetros nominais, esquemas de ensaio, polaridade e caracterización en baleiro e curtocircuíto")

st.divider()

with st.sidebar:
    if os.path.exists(logo_file):
        st.image(logo_file, width=160)
        st.markdown("---")

    st.header("1. Sistema e Ensaio a Visualizar")
    sistema = st.radio("Sistema Eléctrico", ["Trifásico", "Monofásico"], index=0)
    es_trif = (sistema == "Trifásico")

    tipo_ensaio = st.selectbox(
        "Esquema de Ensaio a Representar",
        ["Ensaio de Polaridade", "Ensaio de Baleiro", "Ensaio de Curtocircuíto"],
        index=0
    )

    st.header("2. Datos Nominais de Ensaio")
    c1, c2 = st.columns(2)
    with c1:
        sn = st.number_input("Potencia Sn (VA)", 10.0, 5000000.0, 10000.0 if es_trif else 1000.0, 100.0)
        u1n = st.number_input("Tensión Pri. U1N (V)", 12.0, 36000.0, 400.0 if es_trif else 230.0, 10.0)
    with c2:
        f_red = st.number_input("Frecuencia (Hz)", 40.0, 400.0, 50.0, 10.0)
        u2n = st.number_input("Tensión Sec. U2N (V)", 6.0, 36000.0, 230.0 if es_trif else 24.0, 5.0)

    if es_trif:
        c3, c4 = st.columns(2)
        with c3:
            grupo_con = st.selectbox("Grupo Conexión", ["Dyn", "Yyn", "Yd", "Dd"], index=0)
        with c4:
            indice_hor = st.selectbox("Índice Horario", list(range(12)), index=11)
    else:
        grupo_con = ""
        indice_hor = 0

    st.header("3. Ensaio de Polaridade")
    cp1, cp2, cp3 = st.columns(3)
    with cp1:
        u1_pol = st.number_input("U1 (V)", 1.0, 1000.0, 230.0, 5.0)
    with cp2:
        u2_pol = st.number_input("U2 (V)", 1.0, 1000.0, 24.0, 1.0)
    with cp3:
        u3_med = st.number_input("U3 Volt. (V)", 0.0, 2000.0, 206.0, 1.0)

    st.header("4. Ensaio de Baleiro")
    cb1, cb2, cb3 = st.columns(3)
    with cb1:
        u0_val = st.number_input("U0 (V)", 1.0, 36000.0, u1n, 10.0)
    with cb2:
        i0_val = st.number_input("I0 (A)", 0.01, 500.0, 0.85, 0.05)
    with cb3:
        p0_val = st.number_input("P0 (W)", 0.1, 50000.0, 110.0, 5.0)

    st.header("5. Ensaio de Curtocircuíto")
    cc1, cc2, cc3 = st.columns(3)
    with cc1:
        ucc_val = st.number_input("Ucc (V)", 0.1, 5000.0, 16.0, 0.5)
    with cc2:
        icc_def = round(sn / ((math.sqrt(3.0) if es_trif else 1.0) * u1n), 2)
        icc_val = st.number_input("Icc (A)", 0.1, 2000.0, icc_def, 0.1)
    with cc3:
        pcc_val = st.number_input("Pcc (W)", 0.1, 100000.0, 240.0, 5.0)

# ==============================================================================
# APARTADO 1: CALCULADORA ELEMENTAL DE PARÁMETROS NOMINAIS (FOLLA 1 DO EXCEL)
# ==============================================================================
with st.expander("🧮 Calculadora Elemental de Transformadores (Completar datos coñecidos)", expanded=True):
    st.caption("Introduce os valores coñecidos do transformador (deixa en 0 os descoñecidos) para deducir o resto ou detectar incoherencias:")
    ce1, ce2, ce3, ce4, ce5, ce6 = st.columns(6)
    with ce1:
        c_sn = st.number_input("Sn (VA)", 0.0, 5000000.0, 10000.0, 100.0, key="ce_sn")
    with ce2:
        c_u1 = st.number_input("U1N (V)", 0.0, 36000.0, 400.0, 10.0, key="ce_u1")
    with ce3:
        c_u2 = st.number_input("U2N (V)", 0.0, 36000.0, 0.0, 5.0, key="ce_u2")
    with ce4:
        c_i1 = st.number_input("I1N (A)", 0.0, 5000.0, 0.0, 0.5, key="ce_i1")
    with ce5:
        c_i2 = st.number_input("I2N (A)", 0.0, 5000.0, 0.0, 0.5, key="ce_i2")
    with ce6:
        c_m = st.number_input("Relación m", 0.0, 1000.0, 1.7391, 0.01, key="ce_m")

    res_calc = resolver_calculadora_elemental(sistema, c_sn, c_u1, c_u2, c_i1, c_i2, c_m)
    if res_calc["estado"] == "ok":
        st.success(res_calc["mensaxe"])
        vc = res_calc["valores"]
        rc1, rc2, rc3, rc4, rc5, rc6 = st.columns(6)
        rc1.metric("Sn Calculada", f"{vc['sn']:.1f} VA")
        rc2.metric("U1N Calculada", f"{vc['u1']:.1f} V")
        rc3.metric("U2N Calculada", f"{vc['u2']:.1f} V")
        rc4.metric("I1N Calculada", f"{vc['i1']:.2f} A")
        rc5.metric("I2N Calculada", f"{vc['i2']:.2f} A")
        rc6.metric("Relación m", f"{vc['m']:.4f}")
    elif res_calc["estado"] == "inconexo":
        st.error(res_calc["mensaxe"])
    else:
        st.warning(res_calc["mensaxe"])

st.divider()

# ==============================================================================
# APARTADO 2: RESULTADOS DOS ENSAIOS E ESQUEMAS GRÁFICOS
# ==============================================================================
res = calcular_ensaios({
    "sistema": sistema, "tipo_ensaio": tipo_ensaio, "f": f_red, "sn": sn, "u1n": u1n, "u2n": u2n,
    "grupo_con": grupo_con, "indice_hor": indice_hor,
    "u1_pol": u1_pol, "u2_pol": u2_pol, "u3_medida": u3_med,
    "u0": u0_val, "i0": i0_val, "p0": p0_val,
    "ucc_v": ucc_val, "icc": icc_val, "pcc": pcc_val
})

if es_trif:
    st.info(f"**Polaridade:** {res['tipo_polaridade']} — **Grupo de Conexión:** {res['grupo_con']}{res['indice_hor']}")
else:
    st.info(f"**Polaridade Determinada (Monofásico):** {res['tipo_polaridade']}")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Relación Transformación (m)", f"{res['m']:.4f}", f"I1N: {res['i1n']:.2f} A | I2N: {res['i2n']:.2f} A")
m2.metric("Perdas no Ferro (P_Fe)", f"{res['p0']:.1f} W", f"I0%: {res['i0_pct']:.2f} % | cos φ0: {res['cos_phi0']:.3f}")
m3.metric("Tensión Curtocircuíto (ucc%)", f"{res['ucc_pct']:.2f} %", f"uRcc: {res['urcc_pct']:.2f}% | uXcc: {res['uxcc_pct']:.2f}%")
m4.metric("Impedancia Equiv. (Zcc)", f"{res['zcc']:.3f} Ω", f"Rcc: {res['rcc']:.3f} Ω | Xcc: {res['xcc']:.3f} Ω")

st.subheader(f"Esquema de Conexión ({tipo_ensaio}) e Esquema Final")
fig_esq = xerar_esquemas_ensaio(res)
st.pyplot(fig_esq, use_container_width=True)

st.divider()
st.subheader("Xeración de Memoria de Cálculo Xustificativo (PDF)")
cpdf1, cpdf2 = st.columns(2)
with cpdf1:
    titulo_pdf = st.text_input("Título do Proxecto", "CÁLCULOS ELEMENTAIS E ENSAIOS DE TRANSFORMADORES")
with cpdf2:
    autor_pdf = st.text_input("Nome do Autor", "Máquinas Eléctricas")

pdf_bytes = generar_informe_pdf(titulo_pdf, autor_pdf, res, res_calc)
st.download_button(
    label="📄 Descargar Memoria de Ensaios e Esquemas (PDF)",
    data=pdf_bytes,
    file_name=f"Memoria_Ensaios_Transformador_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
    mime="application/pdf",
    type="primary",
    use_container_width=True
)
