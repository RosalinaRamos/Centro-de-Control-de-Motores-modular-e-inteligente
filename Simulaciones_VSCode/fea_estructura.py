# -*- coding: utf-8 -*-
"""
Script 2: Analisis por elementos finitos (FEA) preliminar del CCM.
 (a) Portico 2D del bastidor de una seccion vertical (elementos viga Euler-Bernoulli)
 (b) Soporte de barras GPO-3 en estado plano de esfuerzos (elementos CST)
Ejecutar en Visual Studio Code: python fea_estructura.py
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import json

plt.rcParams.update({"font.size": 10})

# =====================================================================
# (a) PORTICO 2D DEL BASTIDOR (perfil C 50x40x15x2 mm, acero ASTM A1011)
# =====================================================================
E_ac = 200000.0          # MPa
A_p = 320.0              # mm2
I_p = 140333.0           # mm4
c_p = 25.0               # mm
A_diag = 225.0           # mm2 franja equivalente del panel lateral (1.5 x 150)

niveles = [0, 450, 900, 1350, 1800, 2300]
nodos = []
for y in niveles:
    nodos += [(0.0, y), (300.0, y), (600.0, y)]
nodos = np.array(nodos)
def nid(i_nivel, j):
    return 3 * i_nivel + j

elems = []   # (n1, n2, tipo) tipo 'b' viga, 't' tirante
for i in range(len(niveles) - 1):          # parales
    elems.append((nid(i, 0), nid(i + 1, 0), "b"))
    elems.append((nid(i, 2), nid(i + 1, 2), "b"))
for i in range(len(niveles)):              # travesanos (2 tramos)
    elems.append((nid(i, 0), nid(i, 1), "b"))
    elems.append((nid(i, 1), nid(i, 2), "b"))
for i in range(len(niveles) - 1):          # diagonales equivalentes del panel
    elems.append((nid(i, 0), nid(i + 1, 2), "t"))
    elems.append((nid(i, 2), nid(i + 1, 0), "t"))

nn = len(nodos)
ndof = 3 * nn
K = np.zeros((ndof, ndof))

def k_local(Ae, Ie, L, tipo):
    if tipo == "t":
        k = np.zeros((6, 6))
        k[0, 0] = k[3, 3] = Ae * E_ac / L
        k[0, 3] = k[3, 0] = -Ae * E_ac / L
        return k
    a = E_ac * Ae / L
    b = 12 * E_ac * Ie / L**3
    c = 6 * E_ac * Ie / L**2
    d = 4 * E_ac * Ie / L
    e = 2 * E_ac * Ie / L
    return np.array([[a, 0, 0, -a, 0, 0],
                     [0, b, c, 0, -b, c],
                     [0, c, d, 0, -c, e],
                     [-a, 0, 0, a, 0, 0],
                     [0, -b, -c, 0, b, -c],
                     [0, c, e, 0, -c, d]])

def T_rot(cs, sn):
    T = np.zeros((6, 6))
    R = np.array([[cs, sn, 0], [-sn, cs, 0], [0, 0, 1]])
    T[:3, :3] = R
    T[3:, 3:] = R
    return T

info_el = []
for n1, n2, tipo in elems:
    x1, y1 = nodos[n1]; x2, y2 = nodos[n2]
    L = np.hypot(x2 - x1, y2 - y1)
    cs, sn = (x2 - x1) / L, (y2 - y1) / L
    Ae = A_diag if tipo == "t" else A_p
    kl = k_local(Ae, I_p, L, tipo)
    T = T_rot(cs, sn)
    kg = T.T @ kl @ T
    dofs = [3*n1, 3*n1+1, 3*n1+2, 3*n2, 3*n2+1, 3*n2+2]
    K[np.ix_(dofs, dofs)] += kg
    info_el.append((dofs, kl, T, L, tipo, Ae))

# Cargas: peso de equipos (gavetas) en el centro de cada travesano intermedio
g = 9.81
F = np.zeros(ndof)
masas_nivel = {1: 95, 2: 95, 3: 90, 4: 85, 5: 35}      # kg por nivel (equipos + chapa)
W_total = sum(masas_nivel.values()) * g
Cs = 0.60                                             # coeficiente sismico de componente (Z=0.45, zona 4)
for i, m in masas_nivel.items():
    F[3 * nid(i, 1) + 1] -= m * g                      # vertical
    Fh = Cs * m * g                                    # horizontal sismica
    F[3 * nid(i, 0)] += Fh / 2
    F[3 * nid(i, 2)] += Fh / 2

fijos = []
for j in range(3):
    fijos += [3 * nid(0, j), 3 * nid(0, j) + 1, 3 * nid(0, j) + 2]
libres = np.setdiff1d(np.arange(ndof), fijos)
U = np.zeros(ndof)
U[libres] = np.linalg.solve(K[np.ix_(libres, libres)], F[libres])

sig_el = []
for dofs, kl, T, L, tipo, Ae in info_el:
    ul = T @ U[dofs]
    f = kl @ ul
    N = -f[0]
    if tipo == "t":
        s = abs(N / Ae)
    else:
        M = max(abs(f[2]), abs(f[5]))
        s = abs(N / Ae) + M * c_p / I_p
    sig_el.append(s)
sig_el = np.array(sig_el)
desp_max = np.max(np.hypot(U[0::3], U[1::3]))
sig_max_portico = sig_el.max()
Fy = 230.0   # MPa ASTM A1011 SS Gr33
FS_portico = Fy / sig_max_portico

esc = 60.0
fig, ax = plt.subplots(1, 2, figsize=(9.5, 6.2))
for k, (n1, n2, tipo) in enumerate(elems):
    ax[0].plot(*zip(nodos[n1], nodos[n2]), color="0.6" if tipo == "t" else "k",
               ls="--" if tipo == "t" else "-", lw=0.8 if tipo == "t" else 2)
ax[0].plot(nodos[:, 0], nodos[:, 1], "o", ms=4, color="tab:blue")
for i, m in masas_nivel.items():
    p = nodos[nid(i, 1)]
    ax[0].annotate("", xy=p, xytext=(p[0], p[1] + 160), arrowprops=dict(arrowstyle="->", color="tab:red"))
    ax[0].annotate("", xy=nodos[nid(i, 0)], xytext=(nodos[nid(i, 0)][0] - 160, nodos[nid(i, 0)][1]),
                   arrowprops=dict(arrowstyle="->", color="tab:orange"))
ax[0].set_title("Modelo: portico + panel equivalente")
ax[0].set_aspect("equal"); ax[0].set_xlim(-250, 800); ax[0].set_xlabel("x [mm]"); ax[0].set_ylabel("y [mm]")
ax[0].grid(alpha=.3)

segs, segs_def = [], []
nod_def = nodos + esc * np.c_[U[0::3], U[1::3]]
for n1, n2, tipo in elems:
    segs.append([nodos[n1], nodos[n2]])
    segs_def.append([nod_def[n1], nod_def[n2]])
ax[1].add_collection(LineCollection(segs, colors="0.8", lw=1, linestyles="--"))
lc = LineCollection(segs_def, cmap="jet", lw=3)
lc.set_array(sig_el)
ax[1].add_collection(lc)
cb = fig.colorbar(lc, ax=ax[1]); cb.set_label("Esfuerzo maximo |N/A| + |M|c/I [MPa]")
ax[1].set_xlim(-250, 900); ax[1].set_ylim(-100, 2450); ax[1].set_aspect("equal")
ax[1].set_title(f"Deformada (x{esc:.0f})  umax={desp_max:.2f} mm, smax={sig_max_portico:.1f} MPa")
ax[1].set_xlabel("x [mm]"); ax[1].grid(alpha=.3)
fig.suptitle("FEA del bastidor de una seccion vertical - carga gravitatoria + sismica (Cs = 0,60)")
fig.tight_layout()
fig.savefig("figuras/fig04_fea_bastidor.png", dpi=200)
plt.close(fig)

# =====================================================================
# (b) SOPORTE DE BARRAS GPO-3 (estado plano de esfuerzos, CST)
# =====================================================================
E_g, nu_g, t_g = 13000.0, 0.30, 20.0
Lx, Ly, hmesh = 340.0, 60.0, 2.5
nx, ny = int(Lx / hmesh), int(Ly / hmesh)
xs = np.linspace(0, Lx, nx + 1); ys = np.linspace(0, Ly, ny + 1)
XX, YY = np.meshgrid(xs, ys)
P = np.c_[XX.ravel(), YY.ravel()]
def node(i, j):
    return j * (nx + 1) + i
ranuras = [70.0, 170.0, 270.0]        # centros de fase L1, L2, L3
w_r, d_r = 10.5, 30.0
tris = []
for j in range(ny):
    for i in range(nx):
        xc, yc = (xs[i] + xs[i+1]) / 2, (ys[j] + ys[j+1]) / 2
        if any(abs(xc - r) < w_r / 2 for r in ranuras) and yc > Ly - d_r:
            continue
        if (abs(xc - 20) < 4 or abs(xc - 320) < 4) and abs(yc - 15) < 4:   # agujeros de fijacion M6
            continue
        a, b, c, d = node(i, j), node(i+1, j), node(i+1, j+1), node(i, j+1)
        tris += [(a, b, c), (a, c, d)]
tris = np.array(tris)
usados = np.unique(tris)
mapa = -np.ones(len(P), int); mapa[usados] = np.arange(len(usados))
P = P[usados]; tris = mapa[tris]
nN = len(P)
D = E_g / (1 - nu_g**2) * np.array([[1, nu_g, 0], [nu_g, 1, 0], [0, 0, (1 - nu_g) / 2]])
rows, cols, vals = [], [], []
Bs, Areas = [], []
for tri in tris:
    x = P[tri, 0]; y = P[tri, 1]
    A2 = (x[1]-x[0])*(y[2]-y[0]) - (x[2]-x[0])*(y[1]-y[0])
    b = np.array([y[1]-y[2], y[2]-y[0], y[0]-y[1]])
    c = np.array([x[2]-x[1], x[0]-x[2], x[1]-x[0]])
    B = np.zeros((3, 6))
    B[0, 0::2] = b; B[1, 1::2] = c; B[2, 0::2] = c; B[2, 1::2] = b
    B /= A2
    ke = t_g * (A2 / 2) * B.T @ D @ B
    dofs = np.array([[2*n, 2*n+1] for n in tri]).ravel()
    for p_ in range(6):
        for q_ in range(6):
            rows.append(dofs[p_]); cols.append(dofs[q_]); vals.append(ke[p_, q_])
    Bs.append(B); Areas.append(A2 / 2)
Kg = sp.csr_matrix((vals, (rows, cols)), shape=(2*nN, 2*nN))

Fg = np.zeros(2 * nN)
F_sop = 4117.0
cargas_fase = {70.0: -0.5 * F_sop, 170.0: F_sop, 270.0: -0.5 * F_sop}   # suma de fuerzas internas = 0
for r, Fx in cargas_fase.items():
    xw = r + w_r / 2 if Fx > 0 else r - w_r / 2     # pared que recibe el empuje
    sel = np.where((np.abs(P[:, 0] - xw) < hmesh * 0.6) & (P[:, 1] >= Ly - d_r - 1e-6))[0]
    Fg[2 * sel] += Fx / len(sel)
fijo = np.where(((np.abs(P[:, 0] - 20) <= 6.5) | (np.abs(P[:, 0] - 320) <= 6.5)) & (P[:, 1] <= 1e-6))[0]
fijo2 = np.where(((np.abs(P[:, 0] - 20) <= 5) | (np.abs(P[:, 0] - 320) <= 5)) & (np.abs(P[:, 1] - 15) <= 5.1))[0]
bc = np.unique(np.r_[2 * fijo, 2 * fijo + 1, 2 * fijo2, 2 * fijo2 + 1])
lib = np.setdiff1d(np.arange(2 * nN), bc)
Ug = np.zeros(2 * nN)
Ug[lib] = spla.spsolve(Kg[lib][:, lib].tocsc(), Fg[lib])
vm = []
for tri, B in zip(tris, Bs):
    dofs = np.array([[2*n, 2*n+1] for n in tri]).ravel()
    s = D @ B @ Ug[dofs]
    vm.append(np.sqrt(s[0]**2 - s[0]*s[1] + s[1]**2 + 3*s[2]**2))
vm = np.array(vm)
vm_max = vm.max(); u_g_max = np.max(np.hypot(Ug[0::2], Ug[1::2]))
S_adm_gpo = 69.0
FS_gpo = S_adm_gpo / vm_max

fig, ax = plt.subplots(figsize=(10, 3.6))
esc2 = 80
Pd = P + esc2 * np.c_[Ug[0::2], Ug[1::2]]
pc = PolyCollection(Pd[tris], array=vm, cmap="jet", edgecolors="none")
ax.add_collection(pc)
cb = fig.colorbar(pc, ax=ax, pad=0.01); cb.set_label("von Mises [MPa]")
for r, Fx in cargas_fase.items():
    ax.annotate(f"{Fx/1000:+.2f} kN", xy=(r, Ly + 4), ha="center", fontsize=9)
ax.set_xlim(-5, 345); ax.set_ylim(-5, 72); ax.set_aspect("equal")
ax.set_title(f"Soporte GPO-3 (340x60x20 mm) bajo cortocircuito ip = 73,5 kA\n"
             f"sigma_VM,max = {vm_max:.1f} MPa;  u_max = {u_g_max*1000:.1f} um (deformada x{esc2})", fontsize=10)
ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm]")
fig.tight_layout()
fig.savefig("figuras/fig05_fea_soporte_gpo3.png", dpi=200)
plt.close(fig)

res = dict(n_elem_portico=len(elems), desp_max_portico=round(desp_max, 3),
           sig_max_portico=round(sig_max_portico, 1), FS_portico=round(FS_portico, 2),
           W_seccion_N=round(W_total, 0), n_tri=len(tris), n_nodos_gpo=nN,
           vm_max_gpo=round(vm_max, 2), u_max_gpo_um=round(u_g_max * 1000, 2), FS_gpo=round(FS_gpo, 1))
print(res)
json.dump(res, open("resultados_fea.json", "w"), indent=2)
