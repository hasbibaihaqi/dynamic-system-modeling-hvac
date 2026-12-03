"""
simulation/solver.py
Solver numerik untuk validasi metode Euler manual dan integrasi SciPy (solve_ivp & odeint).
"""
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp, odeint
from models.system_model import (
    get_ambient_temp,
    hvac_controller,
    thermal_ode_system,
    thermal_ode_odeint,
)


def run_manual_validation(params, y0, dt=100.0, t_end=1000.0):
    """Membandingkan integrasi Euler manual 11 titik dengan solve_ivp (RK45) dan odeint."""
    t_manual = np.arange(0.0, t_end + dt, dt)
    n_steps = len(t_manual)

    Tr_euler = np.zeros(n_steps)
    Tw_euler = np.zeros(n_steps)
    u_euler = np.zeros(n_steps)
    dTr_euler = np.zeros(n_steps)
    dTw_euler = np.zeros(n_steps)

    Tr_euler[0], Tw_euler[0] = y0[0], y0[1]

    for i in range(n_steps):
        u_euler[i] = hvac_controller(
            Tr_euler[i], hvac_active=True, T_set=params["T_set"], Kp=params["Kp"]
        )
        dTr, dTw = thermal_ode_system(
            t_manual[i],
            [Tr_euler[i], Tw_euler[i]],
            params,
            hvac_active=True,
            amb_mode="constant",
        )
        dTr_euler[i] = dTr
        dTw_euler[i] = dTw
        if i < n_steps - 1:
            Tr_euler[i + 1] = Tr_euler[i] + dt * dTr
            Tw_euler[i + 1] = Tw_euler[i] + dt * dTw

    sol_rk45 = solve_ivp(
        fun=lambda t, y: thermal_ode_system(t, y, params, hvac_active=True, amb_mode="constant"),
        t_span=(0.0, t_end),
        y0=y0,
        t_eval=t_manual,
        method="RK45",
        rtol=1e-9,
        atol=1e-11,
    )
    sol_odeint = odeint(thermal_ode_odeint, y0, t_manual, args=(params, True, "constant"))

    df_val = pd.DataFrame(
        {
            "No": np.arange(1, n_steps + 1),
            "Waktu_s": t_manual.astype(int),
            "Kontrol_u_%": np.round(u_euler, 2),
            "dTr_dt_Cs": np.round(dTr_euler, 6),
            "dTw_dt_Cs": np.round(dTw_euler, 6),
            "Tr_Manual_Euler_C": np.round(Tr_euler, 4),
            "Tr_solve_ivp_C": np.round(sol_rk45.y[0], 4),
            "Tr_odeint_C": np.round(sol_odeint[:, 0], 4),
            "Selisih_Abs_Tr_C": np.round(np.abs(Tr_euler - sol_rk45.y[0]), 4),
            "Tw_Manual_Euler_C": np.round(Tw_euler, 4),
            "Tw_solve_ivp_C": np.round(sol_rk45.y[1], 4),
        }
    )
    return df_val, t_manual, Tr_euler, Tw_euler, u_euler, sol_rk45


def run_simulation(params, y0, hvac_active=True, amb_mode="constant", t_end=86400.0, n_points=1729):
    """Menjalankan simulasi ODE selama rentang waktu t_end detik."""
    t_eval = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        fun=lambda t, y: thermal_ode_system(t, y, params, hvac_active=hvac_active, amb_mode=amb_mode),
        t_span=(0.0, t_end),
        y0=y0,
        t_eval=t_eval,
        method="RK45",
        rtol=1e-8,
        atol=1e-10,
    )
    Tr_arr = sol.y[0]
    Tw_arr = sol.y[1]
    Tamb_arr = np.array([get_ambient_temp(ti, mode=amb_mode, T_nom=params["T_amb_nom"]) for ti in t_eval])
    u_arr = np.array([hvac_controller(tri, hvac_active=hvac_active, T_set=params["T_set"], Kp=params["Kp"]) for tri in Tr_arr])
    Qhvac_arr = (u_arr / 100.0) * params["Q_hvac_max"]
    trapz_fn = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    energi_kwh = float(trapz_fn(Qhvac_arr, t_eval) / 3.6e6)

    return {
        "t": t_eval,
        "t_jam": t_eval / 3600.0,
        "Tr": Tr_arr,
        "Tw": Tw_arr,
        "Tamb": Tamb_arr,
        "u": u_arr,
        "Qhvac": Qhvac_arr,
        "energi_kwh": energi_kwh,
    }
