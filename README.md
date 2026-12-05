# Sistem Kendali Posisi Motor DC PG28 dengan PID Diskrit pada Mikrokontroler STM32

Repositori kode simulasi PID diskrit untuk Tugas Besar mata kuliah **Sistem Kendali dan Mekanika (ACK3AAB3)** — Kelas **BS1TK-48-REG-06**, **Kelompok 05**.

## Anggota Kelompok 05
- **Ardian Hardiansyah** — 101032300123
- **Kevin Maulana Sofyan** — 101032400170
- **Muhammad Fathan Hakim** — 101032400110
- **Fathanrauf Ahmad Rahardjo** — 101032300135

## Deskripsi Berkas
- `sim_pid.py` — Skrip utama simulasi respons transien *closed-loop* PID diskrit pada plant motor DC PG28 12 V 100 RPM.
- `make_figs.py` — Skrip untuk menghasilkan grafik perbandingan *step response* (kondisi ideal & dengan beban) serta sinyal kendali.
- `hasil_simulasi.csv` — Data keluaran numerik hasil simulasi.

## Cara Menjalankan
1. Pastikan Python 3 dan *library* `numpy` serta `matplotlib` sudah terpasang:
   ```bash
   pip install numpy matplotlib
