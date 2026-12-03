"""
Modul Visualisasi Grafik Ilmiah Menggunakan Matplotlib.
Menyimpan seluruh grafik dalam resolusi tinggi (150 DPI).
"""

import os
import matplotlib.pyplot as plt


def generate_all_plots(
    df_val,
    scenario_results: dict,
    sens_results: dict,
    params: dict,
    output_dir: str = "results/figures",
) -> None:
    """Membuat dan menyimpan 6 grafik utama simulasi."""
    os.makedirs(output_dir, exist_ok=True)
    plt.rcParams["text.usetex"] = False
    plt.rcParams["axes.grid"] = True
    plt.rcParams["grid.alpha"] = 0.35
    plt.rcParams["grid.linestyle"] = "--"

    s1 = scenario_results["S1"]
    s2 = scenario_results["S2"]
    s3 = scenario_results["S3"]
    t_jam = s1["t"] / 3600.0

    # Grafik 1: Validasi Manual vs Numerik
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.5), dpi=150, sharex=True)
    ax1.plot(df_val["Waktu_s"], df_val["Tr_solve_ivp_C"], "b-", lw=2.2, label="solve_ivp (RK45)")
    ax1.plot(df_val["Waktu_s"], df_val["Tr_Manual_Euler_C"], "ro--", lw=1.6, label="Manual Euler (dt=100s)")
    ax1.axhline(params["T_set"], color="green", ls=":", lw=1.5, label="Setpoint 24.0°C")
    ax1.set_ylabel("Suhu Ruangan Tr (°C)")
    ax1.set_title("Grafik 1: Validasi Perhitungan Manual (Euler) vs Simulasi Numerik")
    ax1.legend(loc="upper right")

    ax2.step(df_val["Waktu_s"], df_val["u_Manual_%"], where="post", color="purple", lw=2.0, label="Sinyal Kontrol u(t) (%)")
    ax2.set_xlabel("Waktu Simulasi (detik)")
    ax2.set_ylabel("Kapasitas HVAC (%)")
    ax2.set_ylim(-5, 110)
    ax2.legend(loc="lower left")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafik_1_validasi_manual_vs_numerik.png"))
    plt.close()

    # Grafik 2: Skenario 1 Open-Loop
    plt.figure(figsize=(10, 5), dpi=150)
    plt.plot(t_jam, s1["Tr"], "r-", lw=2.2, label="Suhu Udara Ruangan Tr(t)")
    plt.plot(t_jam, s1["Tw"], "b--", lw=2.2, label="Suhu Massa Dinding Tw(t)")
    plt.plot(t_jam, s1["Tamb"], "k:", lw=1.8, label="Suhu Lingkungan Luar Tamb = 32.0°C")
    plt.axhline(47.0, color="darkred", ls="-.", alpha=0.75, label="Steady State Tr,ss = 47.0°C")
    plt.axhline(42.0, color="navy", ls="-.", alpha=0.75, label="Steady State Tw,ss = 42.0°C")
    plt.title("Grafik 2: Skenario 1 - Respons Termal Open-Loop (HVAC Mati)")
    plt.xlabel("Waktu Simulasi (jam)")
    plt.ylabel("Suhu (°C)")
    plt.legend(loc="center right")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafik_2_skenario1_open_loop.png"))
    plt.close()

    # Grafik 3: Skenario 2 Closed-Loop
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.5), dpi=150, sharex=True)
    ax1.plot(t_jam, s2["Tr"], "b-", lw=2.2, label="Suhu Udara Ruangan Tr(t)")
    ax1.plot(t_jam, s2["Tw"], "darkorange", ls="--", lw=2.2, label="Suhu Massa Dinding Tw(t)")
    ax1.axhline(params["T_set"], color="green", ls="-.", lw=1.6, label="Setpoint 24.0°C")
    ax1.set_ylabel("Suhu (°C)")
    ax1.set_title("Grafik 3: Skenario 2 - Respons Suhu & Kontrol HVAC (Tamb Konstan)")
    ax1.legend(loc="upper right")

    ax2.plot(t_jam, s2["u"], "m-", lw=2.0, label="Sinyal Kontrol HVAC u(t) (%)")
    ax2.set_xlabel("Waktu Simulasi (jam)")
    ax2.set_ylabel("Kapasitas HVAC (%)")
    ax2.set_ylim(-5, 110)
    ax2.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafik_3_skenario2_closed_loop.png"))
    plt.close()

    # Grafik 4: Skenario 3 Gangguan Sinusoidal
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.5), dpi=150, sharex=True)
    ax1.plot(t_jam, s3["Tr"], "b-", lw=2.2, label="Suhu Udara Ruangan Tr(t)")
    ax1.plot(t_jam, s3["Tw"], "darkorange", ls="--", lw=2.2, label="Suhu Massa Dinding Tw(t)")
    ax1.plot(t_jam, s3["Tamb"], "r-.", lw=1.8, label="Suhu Luar Tamb(t) Sinusoidal")
    ax1.axhline(params["T_set"], color="green", ls=":", lw=1.6, label="Setpoint 24.0°C")
    ax1.set_ylabel("Suhu (°C)")
    ax1.set_title("Grafik 4: Skenario 3 - Respons Dinamik dengan Gangguan Suhu Sinusoidal")
    ax1.legend(loc="upper right")

    ax2.plot(t_jam, s3["u"], "teal", lw=2.0, label="Modulasi Kapasitas HVAC u(t) (%)")
    ax2.set_xlabel("Waktu Simulasi (jam)")
    ax2.set_ylabel("Kapasitas HVAC (%)")
    ax2.set_ylim(-5, 110)
    ax2.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafik_4_skenario3_sinusoidal.png"))
    plt.close()

    # Grafik 5: Perbandingan 3 Skenario
    plt.figure(figsize=(10, 5), dpi=150)
    plt.plot(t_jam, s1["Tr"], "r-", lw=2.2, label="Skenario 1: HVAC Mati")
    plt.plot(t_jam, s2["Tr"], "b--", lw=2.2, label="Skenario 2: HVAC Aktif (Tamb Konstan)")
    plt.plot(t_jam, s3["Tr"], "g-.", lw=2.2, label="Skenario 3: HVAC Aktif (Tamb Sinusoidal)")
    plt.axhline(params["T_set"], color="black", ls=":", lw=1.5, label="Setpoint 24.0°C")
    plt.title("Grafik 5: Perbandingan Respons Suhu Udara Ruangan Tr(t) Ketiga Skenario")
    plt.xlabel("Waktu Simulasi (jam)")
    plt.ylabel("Suhu Udara Ruangan Tr(t) (°C)")
    plt.legend(loc="center right")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafik_5_perbandingan_skenario.png"))
    plt.close()

    # Grafik 6: Sensitivitas Kp
    plt.figure(figsize=(10, 5), dpi=150)
    styles = [(20.0, "orange", "--"), (50.0, "blue", "-"), (150.0, "darkgreen", "-.")]
    for kp, col, ls in styles:
        if kp in sens_results:
            r = sens_results[kp]
            plt.plot(t_jam, r["Tr"], color=col, ls=ls, lw=2.0, label=f"Kp = {kp:.0f} %/°C")
    plt.axhline(params["T_set"], color="red", ls=":", lw=1.5, label="Setpoint 24.0°C")
    plt.title("Grafik 6: Analisis Pengaruh Parameter Gain Kontroler Kp")
    plt.xlabel("Waktu Simulasi (jam)")
    plt.ylabel("Suhu Udara Ruangan Tr(t) (°C)")
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "grafik_6_sensitivitas_kp.png"))
    plt.close()