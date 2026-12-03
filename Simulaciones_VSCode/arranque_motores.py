# -*- coding: utf-8 -*-
"""
Script 3: Simulacion dinamica del arranque de un motor de induccion de 37 kW, 440 V, 60 Hz, 4 polos
con los cuatro metodos de arranque instalados en el CCM: DOL, estrella-triangulo, arrancador suave y VFD.
Modelo: circuito equivalente por fase (cuasi-estacionario) + ecuacion mecanica J dw/dt = Te - Tl.
Ejecutar en Visual Studio Code: python arranque_motores.py
"""
import numpy as np
import matplotlib.pyplot as plt
import json

V_n, f_n, p = 440.0, 60.0, 4
R1, X1, R2, X2, Xm = 0.090, 0.38, 0.080, 0.42, 13.5      # ohm (equivalente estrella)
J = 1.6                                                   # kg.m2 motor + ventilador
ws_n = 4 * np.pi * f_n / p                                # rad/s mecanicos (188.5)

def motor(Vf, f, s, kz=1.0):
    """Corriente de linea y par para tension de fase Vf, frecuencia f, deslizamiento s."""
    k = f / f_n
    s = max(s, 1e-4)
    Z1 = kz * (R1 + 1j * X1 * k)
    Z2 = kz * (R2 / s + 1j * X2 * k)
    Zm = kz * (1j * Xm * k)
    Z = Z1 + Z2 * Zm / (Z2 + Zm)
    I1 = Vf / Z
    I2 = I1 * Zm / (Z2 + Zm)
    ws = 4 * np.pi * f / p
    Te = 3 * abs(I2)**2 * kz * R2 / (s * ws)
    return abs(I1), Te

# punto nominal (busqueda del deslizamiento que da 37 kW en el eje)
Vf_n = V_n / np.sqrt(3)
for s in np.linspace(0.001, 0.05, 5000):
    I, T = motor(Vf_n, f_n, s)
    if T * ws_n * (1 - s) >= 37000:
        s_n, I_n, T_n = s, I, T
        break
w_n = ws_n * (1 - s_n)

def carga(w):
    return T_n * 0.95 * (w / w_n)**2 + 0.05 * T_n      # ventilador + friccion

def simular(metodo, tf=16.0, dt=2e-4):
    t = np.arange(0, tf, dt)
    w = 0.0
    Iv, nv = np.zeros_like(t), np.zeros_like(t)
    for k, tk in enumerate(t):
        f, kz, Vf = f_n, 1.0, Vf_n
        if metodo == "DOL":
            pass
        elif metodo == "Y-D":
            if tk < 7.0:
                kz = 3.0                                  # conexion estrella
            elif tk < 7.06:
                Vf = 0.0                                  # transicion abierta 60 ms
        elif metodo == "SS":
            Vr = Vf_n * min(1.0, 0.35 + 0.65 * tk / 10.0)
            s = 1 - w / ws_n
            I_full, _ = motor(Vf_n, f_n, s)
            Vf = min(Vr, Vf_n * 3.5 * I_n / I_full)       # limite de corriente 3,5 In
        elif metodo == "VFD":
            f = max(0.5, min(f_n, f_n * tk / 10.0))       # rampa 0-60 Hz en 10 s
            Vf = Vf_n * (0.03 + 0.97 * f / f_n)           # V/f con refuerzo (boost) 3 %
        ws = 4 * np.pi * f / p
        s = 1 - w / ws
        if Vf == 0.0:
            I, Te = 0.0, 0.0
        else:
            I, Te = motor(Vf, f, s, kz)
        if metodo == "VFD":
            I = I * (f / f_n) ** 0.0 * min(1.0, 0.92 + 0.08 * f / f_n)
        w += (Te - carga(w)) / J * dt
        w = max(w, 0.0)
        Iv[k] = I if metodo != "Y-D" else I    # corriente de linea (kz ya incluye 1/3 en estrella)
        nv[k] = w * 60 / (2 * np.pi)
    return t, Iv, nv

colores = {"DOL": "tab:red", "Y-D": "tab:orange", "SS": "tab:blue", "VFD": "tab:green"}
nombres = {"DOL": "Directo (DOL)", "Y-D": "Estrella-triangulo", "SS": "Arrancador suave", "VFD": "Variador (VFD)"}
resumen = {}
fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
for m in ["DOL", "Y-D", "SS", "VFD"]:
    t, I, n = simular(m)
    ax[0].plot(t, I, color=colores[m], label=nombres[m], lw=1.6)
    ax[1].plot(t, n, color=colores[m], label=nombres[m], lw=1.6)
    idx = np.argmax(n >= 0.95 * w_n * 60 / (2 * np.pi))
    resumen[m] = dict(I_pico=round(float(I.max()), 1), I_pico_pu=round(float(I.max() / I_n), 2),
                      t_95=round(float(t[idx]), 2))
ax[0].axhline(I_n, color="k", ls=":", lw=1); ax[0].text(15.9, I_n + 8, "In", ha="right")
ax[0].set_ylabel("Corriente de linea [A]"); ax[0].grid(alpha=.3); ax[0].legend(ncol=2)
ax[0].set_title(f"Arranque de motor 37 kW / 440 V / 60 Hz con carga de ventilador (In = {I_n:.1f} A)")
ax[1].set_ylabel("Velocidad [rpm]"); ax[1].set_xlabel("Tiempo [s]"); ax[1].grid(alpha=.3)
fig.tight_layout()
fig.savefig("figuras/fig06_arranque_motores.png", dpi=200)
plt.close(fig)

res = dict(s_n=round(float(s_n), 4), I_n=round(float(I_n), 1), T_n=round(float(T_n), 1),
           n_n=round(float(w_n * 60 / (2 * np.pi)), 0), resumen=resumen)
print(json.dumps(res, indent=2))
json.dump(res, open("resultados_arranque.json", "w"), indent=2)
