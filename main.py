"""
Entrypoint Utama Proyek Pemodelan dan Simulasi Sistem Dinamik Termal HVAC.
Menjalankan validasi manual, simulasi 3 skenario, analisis sensitivitas,
serta mengekspor tabel CSV dan grafik PNG ke direktori results/.
"""

import os
from models.system_model import DEFAULT_PARAMS, INITIAL_STATE
from simulation.solver import validate_manual_vs_numeric
from simulation.scenarios import run_all_scenarios, run_kp_sensitivity
from visualization.plots import generate_all_plots


def main() -> None:
    os.makedirs("results/tables", exist_ok=True)
    os.makedirs("results/figures", exist_ok=True)

    print("1. Menjalankan Validasi Perhitungan Manual vs Numerik...")
    df_validasi = validate_manual_vs_numeric(DEFAULT_PARAMS, INITIAL_STATE)
    df_validasi.to_csv("results/tables/tabel_validasi_manual_vs_numerik.csv", index=False)
    print(df_validasi.to_string(index=False))

    print("\n2. Menjalankan Simulasi 3 Skenario (24 Jam)...")
    scenario_results, df_skenario = run_all_scenarios(DEFAULT_PARAMS, INITIAL_STATE)
    df_skenario.to_csv("results/tables/tabel_ringkasan_skenario.csv", index=False)
    print(df_skenario.to_string(index=False))

    print("\n3. Menjalankan Analisis Sensitivitas Gain Kontroler Kp...")
    sens_results = run_kp_sensitivity([20.0, 50.0, 150.0], DEFAULT_PARAMS, INITIAL_STATE)

    print("\n4. Menyimpan Seluruh Grafik ke results/figures/...")
    generate_all_plots(df_validasi, scenario_results, sens_results, DEFAULT_PARAMS)
    print("Selesai! Seluruh output tabel dan grafik berhasil dibuat.")


if __name__ == "__main__":
    main()