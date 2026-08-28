# Android Admin Panel — Panduan Setup

Proyek ini terdiri dari 3 komponen:
- `server/`        — Backend Node.js (jalan di komputer)
- `panel/`         — Antarmuka web admin (buka di browser)
- `android-agent/` — Agen Python (jalan di Termux di HP)

---

## 1. Jalankan Server (di Komputer)

```bash
cd server
npm install
node server.js
```

Server berjalan di `http://localhost:3000`

Cek IP komputer-mu di jaringan lokal:
- Windows: `ipconfig` → cari IPv4
- Mac/Linux: `ifconfig` atau `ip a`

---

## 2. Buka Panel Admin (di Browser)

Cukup buka file `panel/index.html` di browser:
- Isi **URL server**: `ws://<IP-komputer>:3000`
- Isi **Device ID**: `my-android` (sama persis dengan di agent.py)
- Klik **Hubungkan**

Atau bisa juga diakses dari HP lain di jaringan yang sama.

---

## 3. Jalankan Agen di HP Android (Termux)

### Install Termux
Download dari F-Droid (bukan Play Store):
https://f-droid.org/packages/com.termux/

### Setup di Termux

```bash
pkg update && pkg upgrade
pkg install python termux-api
pip install websocket-client
```

### Konfigurasi agent.py

Edit file `agent.py`, ubah 2 baris ini:

```python
SERVER_URL = "ws://192.168.1.x:3000"  # Ganti x dengan IP komputer-mu
DEVICE_ID  = "my-android"             # Nama bebas, tapi sama dengan di panel
```

### Salin ke Termux dan jalankan

```bash
# Dari komputer (pastikan HP terhubung ke jaringan yang sama)
# Salin file agent.py ke HP, lalu di Termux:
python agent.py
```

### Izin Termux API (penting!)

Buka **Termux:API** di HP (install dari F-Droid juga), lalu di Termux:
```bash
termux-setup-storage
```
Izinkan semua permission yang diminta agar baterai, sinyal, dll bisa terbaca.

---

## Alur Kerja

```
HP (agent.py)  →  WebSocket  →  Server (server.js)  →  WebSocket  →  Panel (index.html)
```

- Agen kirim data status setiap 5 detik ke server
- Server meneruskan ke panel
- Panel tampilkan real-time
- Kirim notifikasi dari panel → server → agen → muncul di HP

---

## Troubleshooting

| Masalah | Solusi |
|---------|--------|
| Agent tidak bisa konek | Pastikan IP server benar dan port 3000 tidak diblokir firewall |
| Baterai selalu 0% | Pastikan Termux:API terinstall dan ada izin |
| Panel tidak update | Refresh koneksi, cek DevTools browser untuk error |
| Notif tidak muncul | Izinkan notifikasi untuk Termux di pengaturan HP |

---

## Keamanan

Proyek ini dirancang untuk jaringan lokal (rumah/kantor).
Jangan expose port 3000 ke internet tanpa menambahkan autentikasi terlebih dahulu.
