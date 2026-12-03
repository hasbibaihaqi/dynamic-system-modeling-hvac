# Pemodelan dan Simulasi Sistem Dinamik Termal Ruangan dan Dinding dengan Kontrol HVAC

Proyek akademik mata kuliah **Pemodelan dan Simulasi** yang mengimplementasikan pemodelan sistem dinamik berbasis prinsip kekekalan energi (*2-Node Lumped-Capacitance Room–Wall Thermal System*) menggunakan bahasa pemrograman Python.

---

## 1. Deskripsi Proyek
Proyek ini memodelkan perilaku transien dan *steady-state* dari sistem termal bangunan dua kompartemen—yaitu **suhu udara dalam ruangan $T_r(t)$** dan **suhu massa dinding bangunan $T_w(t)$**—yang berinteraksi dengan beban panas internal $\dot{Q}_{\text{int}}(t)$, variasi suhu udara lingkungan luar $T_{\text{amb}}(t)$, serta aksi pendinginan unit HVAC $\dot{Q}_{\text{hvac}}(t)$ yang dikendalikan secara *closed-loop* berdasarkan *setpoint* $T_{\text{set}} = 24.0^\circ\text{C}$.

## 2. Latar Belakang & Tujuan
* **Latar Belakang:** Dalam rekayasa sistem bangunan dan kendali energi, udara dalam ruangan memiliki kapasitas panas yang kecil sehingga cepat berubah suhu, sedangkan massa dinding bata memiliki inersia termal besar (*thermal lag*) yang menyimpan dan melepaskan panas secara lambat. Memahami dinamika kedua variabel ini sangat penting untuk merancang kendali HVAC yang hemat energi dan menjaga kenyamanan termal penghuni.
* **Tujuan:**
  1. Menurunkan model matematis sistem termal 2-node berbasis Hukum Pertama Termodinamika dalam bentuk *Ordinary Differential Equations* (ODE).
  2. Memvalidasi hasil penurunan matematis menggunakan perhitungan manual 11 titik (Metode Euler) dan membandingkannya dengan solusi numerik `scipy.integrate.solve_ivp` serta `odeint`.
  3. Mensimulasikan dan menganalisis respons sistem pada tiga skenario operasional utama selama 24 jam.

## 3. Persamaan Matematis Sistem
1. **Neraca Energi Udara Ruangan ($T_r$):**
   $$\frac{dT_r(t)}{dt} = \frac{1}{R_{rw} C_r}\left(T_w(t) - T_r(t)\right) + \frac{\dot{Q}_{\text{int}}(t)}{C_r} - \frac{\dot{Q}_{\text{hvac,max}}}{100\, C_r} u(t)$$
2. **Neraca Energi Massa Dinding ($T_w$):**
   $$\frac{dT_w(t)}{dt} = \frac{1}{R_{ow} C_w}\left(T_{\text{amb}}(t) - T_w(t)\right) - \frac{1}{R_{rw} C_w}\left(T_w(t) - T_r(t)\right)$$
3. **Mekanisme Kontrol Proporsional HVAC:**
   $$u(t) = \text{clip}\left(K_p \left(T_r(t) - T_{\text{set}}\right),\; 0,\; 100\right) \quad [\%]$$

## 4. Teknologi yang Digunakan
* **Python 3.10+** & **Google Colab**
* **NumPy** (komputasi numerik dan vektor waktu)
* **SciPy (`solve_ivp`, `odeint`)** (integrasi numerik persamaan diferensial RK45 & LSODA)
* **Pandas** (pengolahan tabel validasi dan ringkasan skenario)
* **Matplotlib** (visualisasi grafik ilmiah resolusi tinggi)

## 5. Struktur Direktori Proyek
```text
dynamic-system-modeling-hvac/
│
├── README.md                              # Dokumentasi utama proyek
├── requirements.txt                       # Daftar dependensi pustaka Python
├── main.py                                # Skrip utama eksekusi simulasi & ekspor hasil
│
├── data/
│   └── system_parameters.csv              # Dataset parameter fisika & kondisi awal
│
├── models/
│   ├── __init__.py
│   └── system_model.py                    # Definisi persamaan ODE, kontroler HVAC, & input
│
├── simulation/
│   ├── __init__.py
│   ├── solver.py                          # Solver numerik (solve_ivp, odeint, Euler manual)
│   └── scenarios.py                       # Konfigurasi dan eksekusi 3 skenario & sensitivitas
│
├── visualization/
│   ├── __init__.py
│   └── plots.py                           # Modul pembuatan 6 grafik Matplotlib
│
├── results/
│   ├── figures/                           # Output grafik simulasi (.png)
│   └── tables/                            # Output tabel validasi & ringkasan skenario (.csv)
│
├── notebooks/
│   └── dynamic_system_modeling.ipynb      # Notebook interaktif Google Colab
│
└── docs/
    └── laporan_project.pdf                # Laporan akademik & tutorial lengkap
```

## 6. Cara Instalasi dan Menjalankan Program
1. **Kloning Repository:**
   ```bash
   git clone https://github.com/hasbibaihaqi/dynamic-system-modeling-hvac.git
   cd dynamic-system-modeling-hvac
   ```
2. **Instalasi Dependensi:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Menjalankan Simulasi Utama:**
   ```bash
   python main.py
   ```
   Seluruh tabel hasil akan tersimpan otomatis di `results/tables/` dan seluruh grafik tersimpan di `results/figures/`.

## 7. Ringkasan Hasil Simulasi (24 Jam)
| Skenario Simulasi | $T_r(0)$ ($^\circ$C) | $T_r(24\text{ jam})$ ($^\circ$C) | $T_w(24\text{ jam})$ ($^\circ$C) | Rata-rata $u(t)$ ($\%$) | Energi Serap HVAC ($\text{kWh}$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Skenario 1:** HVAC Mati (*Open-Loop*) | 30.00 | 46.97 | 41.97 | 0.00 | 0.00 |
| **Skenario 2:** HVAC Aktif ($T_{\text{amb}} = 32^\circ\text{C}$) | 30.00 | 25.12 | 27.41 | 57.53 | 89.75 |
| **Skenario 3:** HVAC Aktif ($T_{\text{amb}}$ Sinusoidal) | 30.00 | 25.05 | 26.82 | 54.09 | 84.38 |

## 8. Identitas Pengembang
* **Nama:** Hasbi Baihaqi
* **NIM:** 301240029
* **Kelas:** IF-5C — Program Studi S1 Teknik Informatika, Universitas Bale Bandung (UNIBBA)