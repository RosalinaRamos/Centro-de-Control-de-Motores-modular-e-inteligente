# -*- coding: utf-8 -*-
"""
Script 5: Estrategia CAM (generacion y verificacion de codigo G), calentamiento de barras,
hoja de ruta (Gantt), estructura de costos, punto de equilibrio y diagrama de trazabilidad.
Ejecutar en Visual Studio Code: python cam_tiempos_costos.py   (requiere haber corrido calculos_ccm.py)
"""
import json, re
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

R = json.load(open("resultados_ccm.json", encoding="utf-8"))

# =====================================================================
# 1. CODIGO G
# =====================================================================
def gcode_barra():
    """Taladrado de barra horizontal Cu 60x10x600 mm: 4 agujeros de empalme + 4 de derivacion."""
    pts = [(25, 15), (25, 45), (575, 15), (575, 45), (150, 30), (250, 30), (350, 30), (450, 30)]
    L = ["%", "O1001 (BARRA CU 60X10X600 - TALADRADO D13)", "(MAQUINA: CENTRO CNC 3 EJES / CERO PIEZA: ESQUINA INF. IZQ.)",
         "G21 G17 G40 G49 G80 G90", "T01 M06 (BROCA HSS-CO D13 PUNTA 118)", "G54", "S979 M03", "M08",
         "G00 X25.000 Y15.000", "G43 Z25.000 H01",
         "G99 G81 X25.000 Y15.000 Z-14.000 R2.000 F146.9"]
    for x, y in pts[1:]:
        L.append(f"X{x:.3f} Y{y:.3f}")
    L += ["G80 M09", "G00 Z50.000 M05", "G91 G28 Z0", "G90 G00 X0 Y300.000", "M30", "%"]
    return pts, L

def gcode_soporte():
    """Fresado del soporte GPO-3 340x60x20: contorno, 3 ranuras 10,5x30 y 2 agujeros M6."""
    L = ["%", "O1002 (SOPORTE GPO-3 340X60X20)", "G21 G17 G40 G49 G80 G90",
         "T02 M06 (FRESA MD D10 Z3)", "G54", "S4775 M03", "G00 X-10.000 Y-10.000", "G43 Z25.000 H02"]
    tray = []
    for zp in (-5.0, -10.0, -15.0, -20.5):
        L += [f"G01 Z{zp:.3f} F300", "G41 D02 G01 X0.000 Y0.000 F716",
              "X340.000", "Y60.000", "X0.000", "Y0.000", "G40 G01 X-10.000 Y-10.000"]
    tray += [(-10, -10), (0, 0), (340, 0), (340, 60), (0, 60), (0, 0), (-10, -10)]
    for xc in (70.0, 170.0, 270.0):
        L += [f"G00 Z5.000", f"G00 X{xc:.3f} Y70.000", "G01 Z-20.500 F300",
              f"G01 Y35.250 F500", f"G01 X{xc-0.25:.3f}", f"G01 X{xc+0.25:.3f}", f"G01 Y70.000", "G00 Z5.000"]
        tray += [(xc, 70), (xc, 35.25), (xc - 0.25, 35.25), (xc + 0.25, 35.25), (xc, 70)]
    L += ["G00 Z50.000", "T03 M06 (BROCA D6.6 PARA M6)", "S2400 M03", "G43 Z25.000 H03",
          "G99 G83 X20.000 Y15.000 Z-21.000 R2.000 Q5.000 F180", "X320.000 Y15.000",
          "G80 G00 Z50.000 M05", "G91 G28 Z0", "G90", "M30", "%"]
    return tray, L

pts_b, g1 = gcode_barra()
tray_s, g2 = gcode_soporte()
open("O1001_barra_cu.nc", "w").write("\n".join(g1))
open("O1002_soporte_gpo3.nc", "w").write("\n".join(g2))

def backplot(lineas):
    """Lector simple de codigo G (G00/G01/G81/G83) para verificar trayectorias en XY."""
    x = y = 0.0; modo = "G00"; rap, cor, hol = [], [], []
    ciclo = False
    for ln in lineas:
        ln = re.sub(r"\(.*?\)", "", ln).strip()
        if not ln or ln == "%":
            continue
        for g in re.findall(r"G(\d+)", ln):
            g = int(g)
            if g in (0, 1): modo = f"G0{g}"; ciclo = False
            if g in (81, 83): ciclo = True
            if g == 80: ciclo = False
        mx = re.search(r"X(-?\d+\.?\d*)", ln); my = re.search(r"Y(-?\d+\.?\d*)", ln)
        if mx or my:
            nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
            (rap if modo == "G00" or ciclo else cor).append(((x, y), (nx, ny)))
            if ciclo: hol.append((nx, ny))
            x, y = nx, ny
    return rap, cor, hol

fig, ax = plt.subplots(2, 1, figsize=(10, 5.8))
for a, prog, titulo, w, h in [(ax[0], g1, "O1001 - Barra Cu 60x10x600 (G81, D13, n = 979 rpm, vf = 146,9 mm/min)", 600, 60),
                              (ax[1], g2, "O1002 - Soporte GPO-3 (contorno G41 + ranuras + G83, n = 4775 rpm, vf = 716 mm/min)", 340, 60)]:
    a.add_patch(plt.Rectangle((0, 0), w, h, fc="#f3e1c7" if w == 600 else "#efe6c0", ec="k"))
    rap, cor, hol = backplot(prog)
    for p, q in rap: a.plot([p[0], q[0]], [p[1], q[1]], "r--", lw=0.8)
    for p, q in cor: a.plot([p[0], q[0]], [p[1], q[1]], "b-", lw=1.6)
    for p in hol: a.add_patch(plt.Circle(p, 6.5 if w == 600 else 3.3, fc="white", ec="b", lw=1.4))
    a.set_aspect("equal"); a.set_title(titulo, fontsize=9); a.grid(alpha=.3)
    a.set_xlim(-20, w + 20); a.set_ylim(-20, h + 20)
ax[1].plot([], [], "r--", label="Rapido G00"); ax[1].plot([], [], "b-", label="Corte G01 / ciclo")
ax[1].legend(loc="upper right", fontsize=8, ncol=2)
fig.tight_layout(); fig.savefig("figuras/fig08_backplot_gcode.png", dpi=200); plt.close(fig)

# =====================================================================
# 2. CALENTAMIENTO TRANSITORIO DE LA BARRA 60x10 (balance termico 1D por metro)
# =====================================================================
A = 600e-6; per = 2 * (0.06 + 0.01); m = A * 8960; c = 385.0
rho20, al = 1.724e-8, 0.00393; h_tot = 9.0; T_in = 45.0
def simular_barra(I, horas=4, dt=1.0):
    t = np.arange(0, horas * 3600, dt); T = np.zeros_like(t, dtype=float); T[0] = T_in
    for k in range(1, len(t)):
        Rp = rho20 * (1 + al * (T[k-1] - 20)) / A * 1.05
        T[k] = T[k-1] + dt * (I**2 * Rp - h_tot * per * (T[k-1] - T_in)) / (m * c)
    return t, T
fig, ax = plt.subplots(figsize=(8.5, 4.4))
res_term = {}
for I, col in [(477, "tab:green"), (800, "tab:blue"), (1000, "tab:red")]:
    t, T = simular_barra(I)
    ax.plot(t / 3600, T, col, label=f"I = {I} A  (T final = {T[-1]:.1f} C)")
    res_term[I] = round(float(T[-1]), 1)
ax.axhline(105, color="k", ls=":"); ax.text(0.1, 106.5, "Limite de referencia 105 C (barras Cu desnudas en envolvente)", fontsize=8)
ax.set_xlabel("Tiempo [h]"); ax.set_ylabel("Temperatura de barra [C]"); ax.grid(alpha=.3); ax.legend()
ax.set_title("Calentamiento transitorio de la barra horizontal Cu 60x10 (aire interior 45 C, h = 9 W/m2K)", fontsize=10)
fig.tight_layout(); fig.savefig("figuras/fig07_termico_barras.png", dpi=200); plt.close(fig)
tau = m * c / (h_tot * per)

# =====================================================================
# 3. HOJA DE RUTA - GANTT (flujos en paralelo)
# =====================================================================
rt = dict(R["routing"])
tareas = [("Corte laser fibra", 0, rt["Corte laser"], "tab:blue"),
          ("Plegado CNC", rt["Corte laser"], rt["Plegado CNC"], "tab:blue"),
          ("Soldadura GMAW zocalo", rt["Corte laser"] + rt["Plegado CNC"], rt["Soldadura GMAW"], "tab:blue"),
          ("Pintura en polvo + curado", rt["Corte laser"] + rt["Plegado CNC"] + rt["Soldadura GMAW"], rt["Pintura en polvo"], "tab:blue"),
          ("Taladrado barras Cu (CNC)", 0, rt["Taladrado barras Cu"], "tab:orange"),
          ("Fresado soportes GPO-3", rt["Taladrado barras Cu"], rt["Fresado GPO-3"], "tab:orange"),
          ("Torneado ejes de mando", rt["Taladrado barras Cu"] + rt["Fresado GPO-3"], rt["Torneado ejes"], "tab:orange"),
          ("Impresion 3D (3 impresoras)", 0, rt["Impresion 3D (cal.)"], "tab:green")]
t_ens0 = rt["Corte laser"] + rt["Plegado CNC"] + rt["Soldadura GMAW"] + rt["Pintura en polvo"]
tareas += [("Ensamble mecanico", t_ens0, rt["Ensamble mecanico"], "tab:purple"),
           ("Cableado y montaje", t_ens0 + rt["Ensamble mecanico"], rt["Cableado y montaje"], "tab:purple"),
           ("Pruebas FAT (IEC 61439)", t_ens0 + rt["Ensamble mecanico"] + rt["Cableado y montaje"], rt["Pruebas FAT"], "tab:red")]
lead = max(a + d for _, a, d, _ in tareas)
fig, ax = plt.subplots(figsize=(10, 4.8))
for i, (n, a, d, c_) in enumerate(tareas):
    ax.barh(i, d / 60, left=a / 60, color=c_, edgecolor="k")
    ax.text((a + d) / 60 + 0.8, i, f"{d/60:.1f} h", va="center", fontsize=8)
ax.set_yticks(range(len(tareas))); ax.set_yticklabels([t[0] for t in tareas], fontsize=8); ax.invert_yaxis()
ax.set_xlabel("Tiempo acumulado [h de taller]"); ax.grid(axis="x", alpha=.3)
ax.set_title(f"Hoja de ruta (routing) - ruta critica = {lead/60:.1f} h  ({lead/60/8:.1f} jornadas de 8 h)", fontsize=10)
fig.tight_layout(); fig.savefig("figuras/fig09_gantt_routing.png", dpi=200); plt.close(fig)

# =====================================================================
# 4. COSTOS Y PUNTO DE EQUILIBRIO
# =====================================================================
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
cat = ["Equipos electricos\ncomprados", "Materiales de\nfabricacion", "Costo de\nmaquina", "Mano de\nobra", "CIF (8 %)"]
val = [R["C_eq"], R["C_mat"], R["C_maq"], R["C_mo"], R["CIF"]]
b = ax[0].bar(cat, np.array(val) / 1000, color=["#1f4e79", "#c87533", "#5b8c5a", "#8e6bb0", "#7f7f7f"])
for r_, v in zip(b, val):
    ax[0].text(r_.get_x() + r_.get_width() / 2, v / 1000 + 2, f"{v/1000:.1f}k\n({v/R['C_unit']*100:.1f} %)", ha="center", fontsize=8)
ax[0].set_ylabel("Miles de soles (S/)"); ax[0].set_ylim(0, 150); ax[0].tick_params(axis="x", labelsize=8)
ax[0].set_title(f"Estructura del costo unitario: S/ {R['C_unit']:,.0f}", fontsize=10)
Q = np.arange(0, 16)
ax[1].plot(Q, R["precio"] * Q / 1e6, "b", lw=2, label="Ingresos")
ax[1].plot(Q, (R["CF_anual"] + R["C_unit"] * Q) / 1e6, "r", lw=2, label="Costo total")
ax[1].axhline(R["CF_anual"] / 1e6, color="0.5", ls="--", label="Costo fijo anual")
ax[1].plot(R["Q_eq"], R["ventas_eq"] / 1e6, "ko"); ax[1].annotate(f"Qeq = {R['Q_eq']:.2f} CCM/ano\nS/ {R['ventas_eq']/1e6:.2f} M",
                                                                  (R["Q_eq"], R["ventas_eq"] / 1e6), (R["Q_eq"] + 1.2, 0.6), arrowprops=dict(arrowstyle="->"), fontsize=8)
ax[1].axvline(R["meta"], color="g", ls=":"); ax[1].text(R["meta"] + 0.2, 0.2, "Meta: 12", color="g", fontsize=8)
ax[1].set_xlabel("CCM vendidos por ano"); ax[1].set_ylabel("Millones de soles"); ax[1].grid(alpha=.3); ax[1].legend(fontsize=8)
ax[1].set_title(f"Punto de equilibrio (P = S/ {R['precio']:,.0f}; margen {R['margen']:.1f} %)", fontsize=10)
fig.tight_layout(); fig.savefig("figuras/fig10_costos_equilibrio.png", dpi=200); plt.close(fig)

# =====================================================================
# 5. DIAGRAMA DE TRAZABILIDAD
# =====================================================================
pasos = [("Recepcion MP\nlote + certificado", "#dbe7f3"), ("Corte laser\nnesting CAM", "#dbe7f3"),
         ("Plegado CNC\n+ control angulo", "#dbe7f3"), ("Mecanizado CNC\nCu / GPO-3 / ejes", "#fde3c8"),
         ("Impresion 3D\nPC-FR / ABS-FR", "#dff0d8"), ("Soldadura +\npintura en polvo", "#dbe7f3"),
         ("Ensamble y\ncableado", "#e8ddf2"), ("Pruebas FAT\nIEC 61439-2", "#f8d7da"), ("Despacho +\ngemelo digital", "#fff3cd")]
fig, ax = plt.subplots(figsize=(12, 3.4))
for i, (txt, col) in enumerate(pasos):
    x = i * 1.32
    ax.add_patch(FancyBboxPatch((x, 0.4), 1.1, 1.0, boxstyle="round,pad=0.03", fc=col, ec="k"))
    ax.text(x + 0.55, 0.9, txt, ha="center", va="center", fontsize=7.5)
    ax.text(x + 0.55, 0.22, f"QR-{i+1:02d}", ha="center", fontsize=7, color="0.3")
    if i < len(pasos) - 1:
        ax.annotate("", xy=(x + 1.3, 0.9), xytext=(x + 1.12, 0.9), arrowprops=dict(arrowstyle="-|>", lw=1.2))
ax.text(5.9, 1.75, "Codigo de trazabilidad: VLT-AAAA-NNN-SS-PP (ano, numero de CCM, seccion, pieza) registrado en cada etapa",
        ha="center", fontsize=8.5, style="italic")
ax.set_xlim(-0.2, 12); ax.set_ylim(0, 2); ax.axis("off")
fig.tight_layout(); fig.savefig("figuras/fig11_trazabilidad.png", dpi=200); plt.close(fig)

out = dict(T_final=res_term, tau_s=round(tau, 0), tau_min=round(tau / 60, 1), lead_min=round(lead, 1),
           lead_h=round(lead / 60, 1), jornadas=round(lead / 60 / 8, 1))
print(out)
json.dump(out, open("resultados_cam.json", "w"), indent=2)
