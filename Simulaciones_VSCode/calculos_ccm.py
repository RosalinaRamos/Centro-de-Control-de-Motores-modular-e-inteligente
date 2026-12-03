# -*- coding: utf-8 -*-
"""
Proyecto Integrador - Manufactura CAM
Tema 5: Centro de Control de Motores (CCM) - VOLTIA iCCM-4S
Script 1: calculos electricos, mecanicos, de tiempos y de costos.
Ejecutar en Visual Studio Code:  python calculos_ccm.py
"""
import json
import math

# ----------------------------------------------------------------------
# 1. DATOS DE LA RED Y LISTA DE MOTORES
# ----------------------------------------------------------------------
V = 440.0          # tension de linea [V]
f = 60.0           # frecuencia [Hz]
FD = 0.85          # factor de demanda/diversidad asumido

# (tag, cantidad, P[kW], eta, fp, metodo, k_arranque = Iarr/In)
motores = [
    ("Bomba de proceso",      2, 75.0, 0.950, 0.87, "VFD",  1.10),
    ("Ventilador extractor",  2, 37.0, 0.940, 0.86, "SS",   3.50),
    ("Compresor",             2, 30.0, 0.935, 0.85, "Y-D",  2.33),
    ("Faja transportadora",   4, 11.0, 0.910, 0.84, "DOL",  7.00),
    ("Agitador",              2,  5.5, 0.890, 0.82, "DOL",  7.00),
    ("Dosificador reversible",2,  2.2, 0.860, 0.80, "DOL-R",6.50),
]

tabla_motores = []
I_total = 0.0
P_total = 0.0
for tag, n, P, eta, fp, met, kar in motores:
    In = P * 1000 / (math.sqrt(3) * V * eta * fp)
    Iarr = kar * In
    tabla_motores.append(dict(tag=tag, n=n, P=P, eta=eta, fp=fp, metodo=met,
                              In=round(In, 1), Iarr=round(Iarr, 1)))
    I_total += n * In
    P_total += n * P

I_dem = FD * I_total

# ----------------------------------------------------------------------
# 2. BARRAS COLECTORAS (Cu-ETP C11000 semiduro)
# ----------------------------------------------------------------------
In_barra_h = 800.0                 # corriente asignada barra horizontal [A]
b_h, h_h = 60.0, 10.0              # 60 x 10 mm
A_h = b_h * h_h                    # mm2
J_h = In_barra_h / A_h             # A/mm2
In_barra_v = 400.0
A_v = 30.0 * 10.0
J_v = In_barra_v / A_v

# Cortocircuito
Icw = 35e3                         # corriente de corta duracion admisible [A] (1 s)
n_pico = 2.1                       # factor n (IEC 61439-1, tabla 7, 20<I<=50 kA)
ip = n_pico * Icw                  # valor de cresta [A]
l_ap = 0.40                        # distancia entre soportes [m]
a_f = 0.10                         # separacion entre fases [m]
mu0_2pi = 2e-7
F_m = mu0_2pi * (math.sqrt(3) / 2) * ip**2 * l_ap / a_f   # fuerza conductor central [N]
M_max = F_m * (l_ap * 1000) / 8.0                         # N.mm (viga continua)
Z_debil = b_h * h_h**2 / 6.0                              # mm3
sigma_m = M_max / Z_debil                                 # MPa
Rp02 = 250.0                                              # MPa (Cu R290)
q = 1.5                                                   # factor de plasticidad
FS_barra = q * Rp02 / sigma_m
F_soporte = 1.1 * F_m                                     # reaccion en soporte [N]

# Esfuerzo termico de cortocircuito (calentamiento adiabatico)
k_cu = 159.0
t_cc = 1.0
S_min = Icw * math.sqrt(t_cc) / k_cu
rho20 = 1.724e-8
alpha = 0.00393
c_cu, d_cu = 385.0, 8960.0
dT_cc = (Icw**2 * t_cc * rho20) / ((A_h * 1e-6)**2 * c_cu * d_cu)

# Perdidas en barras
L_h = 4 * 0.60                     # 4 secciones de 600 mm
T_op = 70.0
rho_T = rho20 * (1 + alpha * (T_op - 20))
R_fase = rho_T * L_h / (A_h * 1e-6)
k_skin = 1.05
P_barras_dem = 3 * I_dem**2 * R_fase * k_skin
P_barras_nom = 3 * In_barra_h**2 * R_fase * k_skin

# ----------------------------------------------------------------------
# 3. CALENTAMIENTO DEL AIRE INTERIOR (IEC TR 60890 simplificado)
# ----------------------------------------------------------------------
P_sec3 = 450.0                     # perdidas seccion 3 (cajones Y-D y DOL) [W]
Ae = 0.36 * 1.4 + 1.38 * 0.9 * 2 + 1.38 * 0.5 * 2   # superficie efectiva [m2]
k_env = 5.5                        # W/m2K chapa pintada
dT_med = P_sec3 / (k_env * Ae)
c_alt = 1.25
dT_top = c_alt * dT_med
T_amb = 30.0

# ----------------------------------------------------------------------
# 4. CHAPA METALICA: PLEGADO
# ----------------------------------------------------------------------
t_ch = 2.0; R_int = 2.0; K = 0.42; theta = 90.0
BA = math.radians(theta) * (R_int + K * t_ch)                 # bend allowance
OSSB = math.tan(math.radians(theta / 2)) * (R_int + t_ch)     # retroceso exterior
BD = 2 * OSSB - BA                                            # deduccion de plegado
# Ejemplo: perfil de puerta 600 x 25 x 25 (pestanas a 90 grados)
L_plana_puerta = 600 + 2 * 25 - 2 * BD
UTS = 360.0; L_pleg = 2200.0; Vmat = 8 * t_ch; C_pl = 1.33
F_pleg = C_pl * UTS * L_pleg * t_ch**2 / Vmat                 # N

# ----------------------------------------------------------------------
# 5. TIEMPOS DE FABRICACION (por CCM de 4 secciones)
# ----------------------------------------------------------------------
# 5.1 Corte laser fibra 3 kW: (pieza, cantidad, perimetro corte [mm], perforaciones, espesor)
laser = [
    ("Paral bastidor (perfil)",      16, 4820, 24, 2.0),
    ("Travesano bastidor",           24, 1460, 10, 2.0),
    ("Puerta seccion / cajon",       22, 2950, 14, 2.0),
    ("Panel lateral",                 2, 5980, 20, 1.5),
    ("Panel posterior",               4, 5860, 22, 1.5),
    ("Techo con rejilla",             4, 6200,120, 1.5),
    ("Placa de montaje galv.",        6, 4300, 40, 2.5),
    ("Bandeja de cajon",             14, 2100, 18, 1.5),
    ("Barrera Forma 3b",             10, 2600,  8, 1.5),
]
v_corte = {1.5: 10000.0, 2.0: 7500.0, 2.5: 6000.0}    # mm/min
t_perf = 0.6 / 60                                       # min por perforacion
t_laser = 0.0
L_corte_total = 0.0
for nom, n, per, perf, esp in laser:
    t_laser += n * (per / v_corte[esp] + perf * t_perf)
    L_corte_total += n * per
t_laser_total = t_laser * 1.25 + 45                     # +25 % recorridos + 45 min carga de planchas

# 5.2 Plegado CNC: numero de dobleces x tiempo por doblez
n_dobleces = 16*4 + 24*2 + 22*4 + 2*4 + 4*4 + 4*4 + 6*2 + 14*4 + 10*2
t_pleg = n_dobleces * 0.35 + 6 * 15                     # 0.35 min/doblez + 6 cambios de utillaje x 15 min

# 5.3 Taladrado de barras de Cu en CNC (agujeros d=13 mm, espesor 10 mm)
D = 13.0; Vc_cu = 40.0; fr = 0.15
n_rpm = 1000 * Vc_cu / (math.pi * D)
vf = fr * n_rpm
L_tal = 10 + 0.3 * D + 2
t_ag = L_tal / vf + 0.05                                 # + retorno rapido
n_agujeros = 3*8*2 + 3*4*4 + 12 + 24                    # horizontales, verticales, neutro, tierra
t_taladro = n_agujeros * t_ag + 30                      # + 30 min de reglaje

# 5.4 Fresado CNC de soportes GPO-3 (fresa de metal duro D=10, z=3)
Dm = 10.0; Vc_gpo = 150.0; fz = 0.05; z = 3
n_fr = 1000 * Vc_gpo / (math.pi * Dm)
vf_fr = fz * z * n_fr
L_fresado = 2 * (340 + 60) * 4 + 3 * (2 * (62 + 12)) * 4   # contorno 4 pasadas + 3 ranuras
n_soportes = 18
t_fresado = n_soportes * (L_fresado / vf_fr + 1.5) + 40

# 5.5 Torneado eje de mando AISI 1045 (D=20, L=180, 2 pasadas)
Vc_ac = 180.0; Dt = 20.0; ft = 0.20
n_t = 1000 * Vc_ac / (math.pi * Dt)
t_torno = 14 * (2 * 180 / (ft * n_t) + 2.0) + 25

# 5.6 Impresion 3D FDM (volumen extruido por pieza [cm3], cantidad)
imp3d = [("Barrera de fases PC-FR", 12, 38.0),
         ("Soporte sensor de temperatura ABS-FR", 12, 9.5),
         ("Carcasa gateway IoT ABS-FR", 1, 145.0),
         ("Porta-etiquetas PETG", 44, 4.2),
         ("Guia de cables PETG", 30, 6.8)]
Q_ext = 0.45 * 0.20 * 60.0 * 0.55          # mm3/s (ancho x capa x velocidad x eficiencia)
t_imp_h = sum(n * V3 * 1000 / Q_ext for _, n, V3 in imp3d) / 3600   # horas maquina
n_impresoras = 3
t_imp_cal = t_imp_h / n_impresoras

# 5.7 Soldadura GMAW zocalo (canal U 100 x 50 x 3)
L_sold = 4 * 2 * (600 + 600) + 4 * 8 * 60
v_sold = 300.0
t_sold = L_sold / v_sold / 0.35             # factor de operacion 35 %

# 5.8 Pintura electrostatica en polvo (lotes)
t_pint = 4 * 60 + 60                        # 4 lotes x 60 min + curado/transporte

# 5.9 Ensamble mecanico y electrico, cableado, pruebas FAT
t_ens_mec = 32 * 60
t_cableado = 46 * 60
t_fat = 12 * 60

routing = [
    ("Corte laser",          t_laser_total),
    ("Plegado CNC",          t_pleg),
    ("Taladrado barras Cu",  t_taladro),
    ("Fresado GPO-3",        t_fresado),
    ("Torneado ejes",        t_torno),
    ("Soldadura GMAW",       t_sold),
    ("Pintura en polvo",     t_pint),
    ("Impresion 3D (cal.)",  t_imp_cal * 60),
    ("Ensamble mecanico",    t_ens_mec),
    ("Cableado y montaje",   t_cableado),
    ("Pruebas FAT",          t_fat),
]
t_total_min = sum(t for _, t in routing)

# ----------------------------------------------------------------------
# 6. COSTOS (soles, precios referenciales nov-2026)
# ----------------------------------------------------------------------
masa_cu = d_cu * (3 * A_h * 1e-6 * L_h + 0.5 * A_h * 1e-6 * L_h + 30*5e-6 * L_h
                  + 4 * 3 * A_v * 1e-6 * 1.9)
masa_acero = 860.0
mat = {
    "Acero LAF/galvanizado (860 kg)": masa_acero * 6.2,
    "Cobre electrolitico barras": masa_cu * 58.0,
    "Soportes GPO-3 (plancha)": 18 * 42.0,
    "Filamentos PC-FR/ABS-FR/PETG": 0.0,  # se calcula abajo
    "Pintura en polvo poliester (11 kg)": 11 * 38.0,
    "Perneria, rivnuts, bisagras, chapas": 1650.0,
    "Canal U zocalo y consumibles soldadura": 980.0,
}
fil = (12*38*1.2/1000*220) + (12*9.5*1.04/1000*180) + (145*1.04/1000*180) + \
      (44*4.2*1.27/1000*85) + (30*6.8*1.27/1000*85)
mat["Filamentos PC-FR/ABS-FR/PETG"] = fil + 60.0   # +purga/soportes

equipos = {
    "Interruptor general 800 A, 50 kA": 9800,
    "Analizador de redes Modbus TCP": 2300,
    "Gateway IoT, switch, fuente 24 V": 6500,
    "VFD 75 kW (2 und)": 53000,
    "Arrancador suave 37 kW (2 und)": 13600,
    "Arrancador Y-D 30 kW (2 und)": 7800,
    "Arrancador DOL 11 kW (4 und)": 5800,
    "Arrancador DOL 5,5 kW (2 und)": 1960,
    "Arrancador DOL-R 2,2 kW (2 und)": 2300,
    "Interruptores derivados MCCB (4 und)": 10000,
    "Sensores de temperatura de barra (12 und)": 3360,
    "Ventiladores con filtro y termostato": 1600,
    "Cables, terminales, borneras, senalizacion": 7500,
}
tarifa_maq = {"Corte laser": 180, "Plegado CNC": 90, "Taladrado barras Cu": 70,
              "Fresado GPO-3": 85, "Torneado ejes": 60, "Soldadura GMAW": 40,
              "Pintura en polvo": 120, "Impresion 3D (cal.)": 8 * n_impresoras}
costo_maq = {k: t / 60 * tarifa_maq[k] for k, t in routing if k in tarifa_maq}
hh = {"Operarios (corte, plegado, CNC, soldadura, pintura)": (t_laser_total + t_pleg + t_taladro + t_fresado + t_torno + t_sold + t_pint) / 60 * 1.0,
      "Tecnicos de ensamble y cableado": (t_ens_mec + t_cableado) / 60,
      "Ingeniero (diseno CAD/CAM, FAT, documentacion)": 40 + t_fat / 60}
tarifa_hh = {"Operarios (corte, plegado, CNC, soldadura, pintura)": 22.0,
             "Tecnicos de ensamble y cableado": 26.0,
             "Ingeniero (diseno CAD/CAM, FAT, documentacion)": 48.0}
costo_mo = {k: hh[k] * tarifa_hh[k] for k in hh}

C_mat = sum(mat.values())
C_eq = sum(equipos.values())
C_maq = sum(costo_maq.values())
C_mo = sum(costo_mo.values())
C_directo = C_mat + C_eq + C_maq + C_mo
CIF = 0.08 * C_directo                     # indirectos variables (energia, embalaje, flete, garantia)
C_unit = C_directo + CIF
precio = 205000.0
margen = (precio - C_unit) / precio
markup = (precio - C_unit) / C_unit
CF_anual = 72000 + 168000 + 48000 + 36000
contrib = precio - C_unit
Q_eq = CF_anual / contrib
ventas_eq = Q_eq * precio
meta = 12
utilidad_meta = meta * contrib - CF_anual

res = dict(
    P_total=P_total, I_total=round(I_total, 1), I_dem=round(I_dem, 1),
    motores=tabla_motores,
    J_h=round(J_h, 3), J_v=round(J_v, 3), ip=ip, F_m=round(F_m, 1), M_max=round(M_max, 0),
    Z_debil=Z_debil, sigma_m=round(sigma_m, 1), FS_barra=round(FS_barra, 2),
    F_soporte=round(F_soporte, 0), S_min=round(S_min, 1), dT_cc=round(dT_cc, 1),
    rho_T=rho_T, R_fase=R_fase, P_barras_dem=round(P_barras_dem, 1), P_barras_nom=round(P_barras_nom, 1),
    Ae=round(Ae, 2), dT_med=round(dT_med, 1), dT_top=round(dT_top, 1), T_top=round(T_amb + dT_top, 1),
    BA=round(BA, 3), OSSB=round(OSSB, 3), BD=round(BD, 3), L_plana_puerta=round(L_plana_puerta, 2),
    F_pleg_N=round(F_pleg, 0), F_pleg_t=round(F_pleg / 9806.65, 1),
    L_corte_total_m=round(L_corte_total / 1000, 1), t_laser=round(t_laser_total, 1),
    n_dobleces=n_dobleces, t_pleg=round(t_pleg, 1),
    n_rpm=round(n_rpm, 0), vf=round(vf, 1), L_tal=round(L_tal, 1), t_ag=round(t_ag, 3),
    n_agujeros=n_agujeros, t_taladro=round(t_taladro, 1),
    n_fr=round(n_fr, 0), vf_fr=round(vf_fr, 1), L_fresado=L_fresado, t_fresado=round(t_fresado, 1),
    n_t=round(n_t, 0), t_torno=round(t_torno, 1),
    Q_ext=round(Q_ext, 2), t_imp_h=round(t_imp_h, 1), t_imp_cal=round(t_imp_cal, 1),
    L_sold=L_sold, t_sold=round(t_sold, 1), t_pint=t_pint,
    routing=[(k, round(t, 1)) for k, t in routing], t_total_min=round(t_total_min, 1),
    t_total_h=round(t_total_min / 60, 1),
    masa_cu=round(masa_cu, 1), mat={k: round(v, 2) for k, v in mat.items()},
    equipos=equipos, costo_maq={k: round(v, 2) for k, v in costo_maq.items()},
    hh={k: round(v, 1) for k, v in hh.items()}, costo_mo={k: round(v, 2) for k, v in costo_mo.items()},
    C_mat=round(C_mat, 2), C_eq=C_eq, C_maq=round(C_maq, 2), C_mo=round(C_mo, 2),
    C_directo=round(C_directo, 2), CIF=round(CIF, 2), C_unit=round(C_unit, 2),
    precio=precio, margen=round(margen * 100, 2), markup=round(markup * 100, 2),
    CF_anual=CF_anual, contrib=round(contrib, 2), Q_eq=round(Q_eq, 2), ventas_eq=round(ventas_eq, 0),
    meta=meta, utilidad_meta=round(utilidad_meta, 0),
)

if __name__ == "__main__":
    with open("resultados_ccm.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    for k, v in res.items():
        if not isinstance(v, (list, dict)):
            print(f"{k:>18s} = {v}")
    print("\nMotores:")
    for m in tabla_motores:
        print(m)
    print("\nRouting:", res["routing"])
    print("Materiales:", res["mat"])
    print("Maquina:", res["costo_maq"])
    print("MO:", res["costo_mo"], res["hh"])
