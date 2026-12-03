"""Modul Integrasi Numerik (Euler Eksplisit, SciPy solve_ivp RK45, dan odeint)."""

import numpy as np
import pandas as pd
from scipy.integrate import odeint, solve_ivp

from models.system_model import (
    DEFAULT_PARAMS,
    INITIAL_STATE,
    get_ambient_temp,
    hvac_controller,
    thermal_ode_odeint,
    thermal_ode_system,
)


def run_euler_manual(
    t_eval: np.ndarray,
    y0: list[float] = INITIAL_STATE,
    p: dict = DEFAULT_PARAMS,
    hvac_active: bool = True,
    amb_mode: str = "constant",
) -> dict:
    """Menjalankan iterasi metode Euler eksplisit langkah demi langkah."""
    n = len(t_eval)
    Tr = np.zeros(n)
    Tw = np.zeros(n)
    u = np.zeros(n)
    dTr_arr = np.zeros(n)
    dTw_arr = np.zeros(n)

    Tr[0], Tw[0] = y0[0], y0[1]
    for i in range(n):
        u[i] = hvac_controller(
            Tr[i], hvac_active=hvac_active, T_set=p["T_set"], Kp=p["Kp"]
        )
        dTr, dTw = thermal_ode_system(
            t_eval[i], [Tr[i], Tw[i]], p, hvac_active=hvac_active, amb_mode=amb_mode
        )
        dTr_arr[i], dTw_arr[i] = dTr, dTw
        if i < n - 1:
            dt = t_eval[i + 1] - t_eval[i]
            Tr[i + 1] = Tr[i] + dt * dTr
            Tw[i + 1] = Tw[i] + dt * dTw

    return {"t": t_eval, "Tr": Tr, "Tw": Tw, "u": u, "dTr": dTr_arr, "dTw": dTw_arr}


def solve_thermal_ode(
    t_eval: np.ndarray,
    y0: list[float] = INITIAL_STATE,
    p: dict = DEFAULT_PARAMS,
    hvac_active: bool = True,
    amb_mode: str = "constant",
) -> dict:
    """Menyelesaikan sistem ODE menggunakan SciPy solve_ivp (RK45)."""
    sol = solve_ivp(
        fun=lambda t, y: thermal_ode_system(
            t, y, p, hvac_active=hvac_active, amb_mode=amb_mode
        ),
        t_span=(float(t_eval[0]), float(t_eval[-1])),
        y0=y0,
        t_eval=t_eval,
        method="RK45",
        rtol=1e-8,
        atol=1e-10,
    )
    Tr_arr = sol.y[0]
    Tw_arr = sol.y[1]
    Tamb_arr = np.array(
        [get_ambient_temp(ti, mode=amb_mode, T_nom=p["T_amb_nom"]) for ti in t_eval]
    )
    u_arr = np.array(
        [
            hvac_controller(tri, hvac_active=hvac_active, T_set=p["T_set"], Kp=p["Kp"])
            for tri in Tr_arr
        ]
    )
    Qhvac_arr = (u_arr / 100.0) * p["Q_hvac_max"]
    energi_kwh = float(np.trapezoid(Qhvac_arr, t_eval) / 3.6e6)

    return {
        "t": t_eval,
        "Tr": Tr_arr,
        "Tw": Tw_arr,
        "Tamb": Tamb_arr,
        "u": u_arr,
        "Qhvac": Qhvac_arr,
        "energi_kwh": energi_kwh,
    }


def validate_manual_vs_numeric(
    p: dict = DEFAULT_PARAMS, y0: list[float] = INITIAL_STATE
) -> pd.DataFrame:
    """Membandingkan 11 titik perhitungan manual Euler dengan solve_ivp dan odeint."""
    t_manual = np.arange(0.0, 1000.0 + 100.0, 100.0)
    euler_res = run_euler_manual(
        t_manual, y0=y0, p=p, hvac_active=True, amb_mode="constant"
    )
    rk45_res = solve_thermal_ode(
        t_manual, y0=y0, p=p, hvac_active=True, amb_mode="constant"
    )
    odeint_res = odeint(thermal_ode_odeint, y0, t_manual, args=(p, True, "constant"))

    return pd.DataFrame(
        {
            "No": np.arange(1, len(t_manual) + 1),
            "Waktu_s": t_manual.astype(int),
            "u_Manual_%": np.round(euler_res["u"], 2),
            "Tr_Manual_Euler_C": np.round(euler_res["Tr"], 4),
            "Tr_solve_ivp_C": np.round(rk45_res["Tr"], 4),
            "Tr_odeint_C": np.round(odeint_res[:, 0], 4),
            "Selisih_Abs_Tr_C": np.round(np.abs(euler_res["Tr"] - rk45_res["Tr"]), 4),
            "Tw_Manual_Euler_C": np.round(euler_res["Tw"], 4),
            "Tw_solve_ivp_C": np.round(rk45_res["Tw"], 4),
        }
    )
