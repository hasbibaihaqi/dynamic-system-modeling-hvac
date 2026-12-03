"""
Modul Definisi Model Matematis Sistem Dinamik Termal Ruangan dan Dinding.
Mengimplementasikan neraca energi 2-node dan hukum kontrol proporsional HVAC.
"""

import numpy as np

DEFAULT_PARAMS = {
    "Cr": 5.0e5,          # Kapasitas termal efektif udara ruangan [J/K]
    "Cw": 1.0e7,          # Kapasitas termal massa dinding bata [J/K]
    "R_rw": 0.002,        # Resistansi termal dinding ke ruang [K/W]
    "R_ow": 0.004,        # Resistansi termal luar ke dinding [K/W]
    "Q_int": 2500.0,      # Beban panas internal [W]
    "Q_hvac_max": 6500.0, # Kapasitas pendinginan maksimum HVAC [W]
    "T_set": 24.0,        # Setpoint suhu ruangan [°C]
    "Kp": 50.0,           # Penguatan kontroler proporsional [%/°C]
    "T_amb_nom": 32.0,    # Suhu udara lingkungan luar nominal [°C]
}

INITIAL_STATE = [30.0, 31.0]  # [Tr(0), Tw(0)] dalam °C


def get_ambient_temp(t: float, mode: str = "constant", T_nom: float = 32.0) -> float:
    """Menghitung suhu lingkungan luar T_amb(t) [°C]."""
    if mode == "constant":
        return float(T_nom)
    if mode == "sinusoidal":
        return float(30.0 + 4.0 * np.sin(2.0 * np.pi * t / 86400.0))
    raise ValueError(f"Mode suhu lingkungan '{mode}' tidak didukung.")


def hvac_controller(
    Tr: float, hvac_active: bool = True, T_set: float = 24.0, Kp: float = 50.0
) -> float:
    """Menghitung persentase kapasitas pendinginan HVAC u(t) dalam [0, 100%]."""
    if not hvac_active:
        return 0.0
    error = Tr - T_set
    return float(np.clip(Kp * error, 0.0, 100.0))


def thermal_ode_system(
    t: float,
    state: list[float],
    p: dict,
    hvac_active: bool = True,
    amb_mode: str = "constant",
) -> list[float]:
    """
    Sistem ODE 2-Node Termal Ruangan dan Dinding:
      dTr/dt = (Tw - Tr)/(R_rw*Cr) + Q_int/Cr - Q_hvac/Cr
      dTw/dt = (T_amb - Tw)/(R_ow*Cw) - (Tw - Tr)/(R_rw*Cw)
    """
    Tr, Tw = state
    T_amb = get_ambient_temp(t, mode=amb_mode, T_nom=p["T_amb_nom"])
    u = hvac_controller(Tr, hvac_active=hvac_active, T_set=p["T_set"], Kp=p["Kp"])
    Q_hvac = (u / 100.0) * p["Q_hvac_max"]

    dTr_dt = ((Tw - Tr) / (p["R_rw"] * p["Cr"])) + (p["Q_int"] / p["Cr"]) - (Q_hvac / p["Cr"])
    dTw_dt = ((T_amb - Tw) / (p["R_ow"] * p["Cw"])) - ((Tw - Tr) / (p["R_rw"] * p["Cw"]))
    return [dTr_dt, dTw_dt]


def thermal_ode_odeint(
    state: list[float],
    t: float,
    p: dict,
    hvac_active: bool = True,
    amb_mode: str = "constant",
) -> list[float]:
    """Wrapper urutan argumen (y, t) untuk scipy.integrate.odeint."""
    return thermal_ode_system(t, state, p, hvac_active=hvac_active, amb_mode=amb_mode)