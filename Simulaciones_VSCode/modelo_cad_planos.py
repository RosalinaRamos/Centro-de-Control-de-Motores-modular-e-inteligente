# -*- coding: utf-8 -*-
"""
Script 4: Modelo CAD 3D parametrico simplificado del CCM VOLTIA iCCM-4S, vista explosionada,
plano 2D de vista frontal/lateral y diagrama unifilar.
Ejecutar en Visual Studio Code: python modelo_cad_planos.py
"""
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

RAL7035 = "#d7d7d0"; RAL7022 = "#4b4a44"; NEGRO = "#202020"; COBRE = "#c87533"
NARANJA = "#f08a24"; AZUL = "#1f4e79"; GPO = "#c9b26b"

def caja(ax, x, y, z, dx, dy, dz, color, alpha=1.0, ec="k", lw=0.3, solo=None):
    v = np.array([[x, y, z], [x+dx, y, z], [x+dx, y+dy, z], [x, y+dy, z],
                  [x, y, z+dz], [x+dx, y, z+dz], [x+dx, y+dy, z+dz], [x, y+dy, z+dz]])
    caras = [[v[0], v[1], v[2], v[3]], [v[4], v[5], v[6], v[7]], [v[0], v[1], v[5], v[4]],
             [v[2], v[3], v[7], v[6]], [v[1], v[2], v[6], v[5]], [v[4], v[7], v[3], v[0]]]
    if solo == "front":
        caras = [caras[2]]
    elif solo == "nofront":
        caras = [c for i, c in enumerate(caras) if i != 2]
    import matplotlib.colors as mc
    rgba = mc.to_rgba(color, alpha)
    for cara in caras:
        _F.append(cara); _C.append(rgba); _E.append(ec); _L.append(lw)

_F, _C, _E, _L = [], [], [], []
def render(ax):
    pc = Poly3DCollection(_F, facecolors=_C, edgecolors=_E, linewidths=_L)
    ax.add_collection3d(pc)
    _F.clear(); _C.clear(); _E.clear(); _L.clear()

W_s, D_s, H_s, Hz = 600, 600, 2300, 100
puertas = {0: [450, 450, 700, 300], 1: [950, 950], 2: [450, 450, 300, 300, 400],
           3: [300, 300, 300, 300, 300, 300, 100]}
etiquetas = {0: ["SS-1 37 kW", "SS-2 37 kW", "INT. GENERAL 800 A", "MEDICION + IoT"],
             1: ["VFD-1 75 kW", "VFD-2 75 kW"],
             2: ["Y-D 30 kW", "Y-D 30 kW", "DOL 11 kW", "DOL 11 kW", "RESERVA"],
             3: ["DOL 11 kW", "DOL 11 kW", "DOL 5,5 kW", "DOL 5,5 kW", "DOL-R 2,2", "DOL-R 2,2", ""]}

def ccm_3d(ax):
    for s in range(4):
        x0 = s * W_s
        caja(ax, x0, 0, 0, W_s, D_s, Hz, NEGRO, solo="nofront"); caja(ax, x0, 0, 0, W_s, D_s, Hz, NEGRO, solo="front")                          # zocalo
        caja(ax, x0, 2, Hz, W_s, D_s - 2, H_s, "#c4c4bd", ec="0.35", solo="nofront")             # envolvente
        caja(ax, x0 + 5, -6, Hz + 1900 + 10, W_s - 10, 6, 290, RAL7035, ec="0.2", lw=0.6, solo="front")  # tapa barras
        z = Hz + 10
        for h in puertas[s]:
            caja(ax, x0 + 5, -6, z, 440, 6, h - 8, RAL7035, ec="0.2", lw=0.6, solo="front")
            caja(ax, x0 + 400, -14, z + h / 2 - 30, 20, 8, 60, NEGRO)    # manija
            z += h
        caja(ax, x0 + 450, -6, Hz + 10, 145, 6, 1890, "#cfcfc8", ec="0.2", lw=0.6, solo="front")  # ducto vertical
        if s == 1:
            for zz in (Hz + 300, Hz + 1250):
                caja(ax, x0 + 120, -10, zz, 200, 5, 200, "#9a9a95", ec="0.3", solo="front")  # rejillas ventilacion
    caja(ax, 0, 0, Hz + H_s, 4 * W_s, D_s, 40, "#bdbdb6", ec="0.3")      # techo
    caja(ax, 20, -12, Hz + 2040, 260, 6, 70, AZUL, ec="k", solo="front")                 # placa de marca
    render(ax)
    ax.set_xlim(0, 2400); ax.set_ylim(-400, 1000); ax.set_zlim(0, 2500)
    ax.set_box_aspect((2400, 1400, 2500))
    ax.view_init(elev=18, azim=-62)
    ax.set_axis_off()

fig = plt.figure(figsize=(9, 7.5))
ax = fig.add_subplot(111, projection="3d")
ccm_3d(ax)
ax.set_title("Modelo CAD 3D parametrico - CCM VOLTIA iCCM-4S (4 secciones, 2400 x 600 x 2440 mm)", fontsize=10)
fig.tight_layout()
fig.savefig("figuras/fig01_cad_ccm_3d.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ------------------ Vista explosionada de una seccion ------------------
fig = plt.figure(figsize=(9, 7.5))
ax = fig.add_subplot(111, projection="3d")
caja(ax, 0, 0, 0, 600, 600, 100, NEGRO)                                     # zocalo
for xx in (0, 560):
    for yy in (0, 560):
        caja(ax, xx, yy, 300, 40, 40, 2300, "#8a8a85", ec="0.2")            # parales (desplazados +200)
for zz in (300, 2560):
    caja(ax, 0, 0, zz, 600, 40, 40, "#8a8a85"); caja(ax, 0, 560, zz, 600, 40, 40, "#8a8a85")
caja(ax, -700, 0, 300, 2, 600, 2300, RAL7035, alpha=0.55)                  # panel lateral explosionado
caja(ax, 0, 1100, 300, 600, 2, 2300, RAL7035, alpha=0.55)                  # panel posterior
caja(ax, 40, 700, 2350, 520, 2, 160, "#bbbbbb", alpha=0.9)                 # barrera Forma 3b
for k, xx in enumerate((150, 250, 350)):                                    # barras verticales
    caja(ax, xx, 760, 400, 30, 10, 1900, COBRE, ec="0.3")
for k, zz in enumerate((2380, 2460, 2540)):                                 # barras horizontales
    caja(ax, -200, 820, zz, 1000, 10, 60, COBRE, ec="0.3")
for zz in (2370, 2450, 2530):
    for xx in (-150, 650):
        caja(ax, xx, 800, zz - 5, 20, 40, 75, GPO, ec="0.3")                # soportes GPO-3
for k in range(3):
    caja(ax, 140 + 100 * k, 740, 1500, 50, 40, 8, NARANJA, ec="k")         # barreras PC-FR 3D
caja(ax, 40, -700, 900, 420, 520, 380, "#a7a7a0", ec="0.3")                # gaveta extraida
caja(ax, 120, -720, 1000, 120, 60, 160, "#3a6ea5", ec="k")                 # contactor (equipo)
caja(ax, 280, -720, 1000, 120, 60, 160, "#3a6ea5", ec="k")
caja(ax, 40, -1200, 900, 440, 6, 450, RAL7035, ec="0.2")                   # puerta gaveta
render(ax)
ax.text(-700, 0, 2700, "Panel lateral 1,5 mm", fontsize=8)
ax.text(300, 1100, 2450, "Panel posterior", fontsize=8)
ax.text(-300, 820, 2780, "Barras Cu 60x10 + soportes GPO-3", fontsize=8)
ax.text(40, -1200, 1450, "Puerta 2,0 mm", fontsize=8)
ax.text(300, -700, 1420, "Gaveta extraible", fontsize=8)
ax.text(450, 740, 1350, "Barreras PC-FR (3D)", fontsize=8, color="#b35a00")
ax.set_xlim(-750, 1000); ax.set_ylim(-1250, 1200); ax.set_zlim(0, 2900)
ax.set_box_aspect((1750, 2450, 2900)); ax.view_init(elev=16, azim=-50); ax.set_axis_off()
ax.set_title("Vista explosionada de una seccion vertical (modelo parametrico)", fontsize=10)
fig.tight_layout()
fig.savefig("figuras/fig02_vista_explosionada.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ------------------ Plano 2D: vista frontal y lateral ------------------
def cota(ax, p1, p2, txt, off=0, vertical=False):
    if vertical:
        ax.annotate("", xy=(p1[0] + off, p1[1]), xytext=(p2[0] + off, p2[1]),
                    arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(p1[0] + off - 25, (p1[1] + p2[1]) / 2, txt, rotation=90, va="center", ha="right", fontsize=7)
    else:
        ax.annotate("", xy=(p1[0], p1[1] + off), xytext=(p2[0], p2[1] + off),
                    arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text((p1[0] + p2[0]) / 2, p1[1] + off + 25, txt, ha="center", fontsize=7)

fig, ax = plt.subplots(1, 2, figsize=(11.5, 6.6), gridspec_kw=dict(width_ratios=[2.6, 1]))
a = ax[0]
a.add_patch(plt.Rectangle((0, 0), 2400, 100, fc="0.25", ec="k"))
for s in range(4):
    x0 = s * 600
    a.add_patch(plt.Rectangle((x0, 100), 600, 2300, fc="none", ec="k", lw=1.2))
    a.add_patch(plt.Rectangle((x0 + 5, 2010), 590, 380, fc="0.93", ec="k", lw=0.6))
    z = 110
    for h, et in zip(puertas[s], etiquetas[s]):
        a.add_patch(plt.Rectangle((x0 + 5, z), 440, h - 8, fc="0.96", ec="k", lw=0.6))
        a.add_patch(plt.Rectangle((x0 + 400, z + h / 2 - 30), 20, 60, fc="k"))
        if et:
            a.text(x0 + 220, z + h / 2, et, ha="center", va="center", fontsize=6.5)
        z += h
    a.add_patch(plt.Rectangle((x0 + 450, 110), 145, 1890, fc="0.9", ec="k", lw=0.6))
    a.text(x0 + 522, 1050, "DUCTO VERTICAL", rotation=90, ha="center", va="center", fontsize=6)
    a.text(x0 + 300, 2200, f"SECCION {s+1}", ha="center", fontsize=7, weight="bold")
a.text(1200, 2300, "BARRAS HORIZONTALES Cu 60x10 - 800 A", ha="center", fontsize=6.5)
cota(a, (0, 0), (2400, 0), "2400", off=-150)
cota(a, (0, -40), (600, -40), "600", off=-40)
cota(a, (0, 0), (0, 2400), "2400 (2300 + zocalo 100)", off=-60, vertical=True)
cota(a, (2400, 2010), (2400, 2400), "390", off=60, vertical=False) if False else None
a.set_xlim(-250, 2550); a.set_ylim(-300, 2550); a.set_aspect("equal"); a.axis("off")
a.set_title("VISTA FRONTAL - CCM VOLTIA iCCM-4S   (cotas en mm, escala 1:25)", fontsize=9)
b = ax[1]
b.add_patch(plt.Rectangle((0, 0), 600, 100, fc="0.25", ec="k"))
b.add_patch(plt.Rectangle((0, 100), 600, 2300, fc="none", ec="k", lw=1.2))
b.add_patch(plt.Rectangle((420, 2080), 10, 270, fc=COBRE, ec="k"))
for zz in (2120, 2200, 2280):
    b.add_patch(plt.Rectangle((400, zz), 60, 10, fc=COBRE, ec="k", lw=0.4))
b.add_patch(plt.Rectangle((380, 300), 10, 1700, fc=COBRE, ec="k"))
b.text(470, 2380, "Barras H", fontsize=6.5); b.text(395, 1100, "Barras V", fontsize=6.5, rotation=90)
b.add_patch(plt.Rectangle((40, 150), 300, 1850, fc="0.95", ec="0.4", ls="--"))
b.text(190, 1100, "Zona de gavetas\n(IP54, Forma 3b)", ha="center", fontsize=6.5)
cota(b, (0, 0), (600, 0), "600", off=-150)
b.set_xlim(-150, 750); b.set_ylim(-300, 2550); b.set_aspect("equal"); b.axis("off")
b.set_title("VISTA LATERAL (corte A-A)", fontsize=9)
fig.text(0.99, 0.01, "Plano: VLT-CCM-001 Rev.0 | Dibujo: Brito Cabello H. R. | Tol. general ISO 2768-m | Chapa ASTM A1011 SS Gr33",
         ha="right", fontsize=7)
fig.tight_layout()
fig.savefig("figuras/fig03_plano_2d_frontal_lateral.png", dpi=200)
plt.close(fig)

# ------------------ Diagrama unifilar simplificado ------------------
fig, ax = plt.subplots(figsize=(11, 5.2))
ax.plot([0.5, 0.5], [9.2, 7.8], "k", lw=2)
ax.add_patch(plt.Circle((0.5, 9.5), 0.3, fc="none", ec="k")); ax.add_patch(plt.Circle((0.5, 9.1), 0.3, fc="none", ec="k"))
ax.text(1.0, 9.35, "Transformador 1000 kVA\n10/0,44 kV, Dyn5, uk = 5,75 %", fontsize=8)
ax.plot([0.4, 0.6], [8.3, 8.6], "k", lw=2); ax.text(0.75, 8.35, "Q0: Int. general 800 A, 50 kA", fontsize=8)
ax.plot([0.5, 10.5], [7.8, 7.8], color=COBRE, lw=5)
ax.text(10.6, 7.75, "Barras 440 V - 800 A\nIcw 35 kA/1 s", fontsize=8)
alim = [("VFD 75 kW", "M1 bomba"), ("VFD 75 kW", "M2 bomba"), ("SS 37 kW", "M3 vent."), ("SS 37 kW", "M4 vent."),
        ("Y-D 30 kW", "M5 compr."), ("Y-D 30 kW", "M6 compr."), ("DOL 11 kW x4", "M7-M10"),
        ("DOL 5,5 kW x2", "M11-M12"), ("DOL-R 2,2 x2", "M13-M14"), ("Analizador +\nGateway IoT", "Modbus/MQTT")]
for i, (eq, mo) in enumerate(alim):
    x = 1.0 + i * 1.0
    ax.plot([x, x], [7.8, 3.0], "k", lw=1.2)
    ax.plot([x - 0.08, x + 0.08], [7.0, 7.25], "k", lw=1.5)
    ax.add_patch(plt.Rectangle((x - 0.35, 5.2), 0.7, 1.0, fc="#e8eef6" if i < 9 else "#fff3e0", ec="k"))
    ax.text(x, 5.7, eq, ha="center", va="center", fontsize=6.5)
    if i < 9:
        ax.add_patch(plt.Circle((x, 2.6), 0.38, fc="white", ec="k")); ax.text(x, 2.6, "M", ha="center", va="center")
    ax.text(x, 1.8, mo, ha="center", fontsize=6.5)
ax.set_xlim(0, 12.2); ax.set_ylim(1.3, 10); ax.axis("off")
ax.set_title("Diagrama unifilar simplificado del CCM (440 V, 60 Hz, 343,4 kW instalados)", fontsize=10)
fig.tight_layout()
fig.savefig("figuras/fig00_unifilar.png", dpi=200)
plt.close(fig)
print("Figuras CAD y planos generadas.")
