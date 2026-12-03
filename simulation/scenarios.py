"""Modul Eksekusi 3 Skenario Simulasi Utama dan Analisis Sensitivitas Parameter."""

from __future__ import annotations

import numpy as np
import pandas as pd

from models.system_model import DEFAULT_PARAMS, INITIAL_STATE
from simulation.solver import solve_thermal_ode


def run_all_scenarios(
    p: dict = DEFAULT_PARAMS, y0: list[float] = INITIAL_STATE
) -> tuple[dict, pd.DataFrame]:
    """Menjalankan Skenario 1, 2, dan 3 selama 24 jam (86.400 detik)."""
    t_sim = np.linspace(0.0, 86400.0, 1729)

    s1 = solve_thermal_ode(t_sim, y0=y0, p=p, hvac_active=False, amb_mode="constant")
    s2 = solve_thermal_ode(t_sim, y0=y0, p=p, hvac_active=True, amb_mode="constant")
    s3 = solve_thermal_ode(t_sim, y0=y0, p=p, hvac_active=True, amb_mode="sinusoidal")

    results = {"S1": s1, "S2": s2, "S3": s3}

    summary_rows = []
    labels = [
        ("S1", "Skenario 1: HVAC Mati (Open-Loop)"),
        ("S2", "Skenario 2: HVAC Aktif (Tamb Konstan 32°C)"),
        ("S3", "Skenario 3: HVAC Aktif (Tamb Sinusoidal 26-34°C)"),
    ]
    for key, label in labels:
        r = results[key]
        summary_rows.append(
            {
                "Skenario": label,
                "Tr_Awal_C": y0[0],
                "Tr_Akhir_24j_C": round(float(r["Tr"][-1]), 2),
                "Tr_Maks_C": round(float(np.max(r["Tr"])), 2),
                "Tr_Min_C": round(float(np.min(r["Tr"])), 2),
                "Tw_Akhir_24j_C": round(float(r["Tw"][-1]), 2),
                "u_Rata2_%": round(float(np.mean(r["u"])), 2),
                "Energi_Serap_kWh": round(float(r["energi_kwh"]), 2),
            }
        )

    return results, pd.DataFrame(summary_rows)


def run_kp_sensitivity(
    kp_values: list[float] | None = None,
    p: dict = DEFAULT_PARAMS,
    y0: list[float] = INITIAL_STATE,
) -> dict:
    """Menjalankan simulasi sensitivitas gain kontroler proporsional Kp."""
    if kp_values is None:
        kp_values = [20.0, 50.0, 150.0]

    t_sim = np.linspace(0.0, 86400.0, 1729)
    sens_results = {}
    for kp in kp_values:
        p_mod = p.copy()
        p_mod["Kp"] = kp
        sens_results[kp] = solve_thermal_ode(
            t_sim, y0=y0, p=p_mod, hvac_active=True, amb_mode="constant"
        )

    return sens_results