#!/usr/bin/env python3
"""
Android Admin Agent — jalankan di Termux di HP Android-mu.
Install dulu: pkg install python termux-api && pip install websocket-client
"""

import json
import time
import subprocess
import threading
import websocket

SERVER_URL = "ws://192.168.1.x:3000"  # Ganti dengan IP komputer-mu
DEVICE_ID  = "my-android"             # Harus sama dengan Device ID di panel

def run(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, text=True).strip()
    except Exception:
        return ""

def get_battery():
    out = run("termux-battery-status")
    try:
        return json.loads(out).get("percentage", 0)
    except:
        return 0

def get_ram():
    out = run("cat /proc/meminfo")
    total = avail = 0
    for line in out.splitlines():
        if line.startswith("MemTotal"):
            total = int(line.split()[1])
        if line.startswith("MemAvailable"):
            avail = int(line.split()[1])
    if total == 0:
        return 0
    return round((total - avail) / total * 100)

def get_storage():
    out = run("df /data")
    try:
        parts = out.splitlines()[1].split()
        used  = int(parts[2])
        total = int(parts[1])
        return round(used / total * 100)
    except:
        return 0

def get_ip():
    return run("ip route get 1 | awk '{print $7; exit}'") or "tidak diketahui"

def get_signal():
    out = run("termux-telephony-cellinfo")
    try:
        info = json.loads(out)
        if info:
            rat = info[0].get("type", "").upper()
            return rat if rat else "WiFi"
    except:
        pass
    return "WiFi"

def collect_status():
    return {
        "type":    "status",
        "battery": get_battery(),
        "ram":     get_ram(),
        "storage": get_storage(),
        "ip":      get_ip(),
        "signal":  get_signal(),
        "model":   run("getprop ro.product.model") or "Android",
        "android": run("getprop ro.build.version.release") or "?",
    }

def show_notification(message):
    run(f'termux-notification --title "Admin Panel" --content "{message}"')
    print(f"[NOTIF] {message}")

class AdminAgent:
    def __init__(self):
        self.ws = None
        self.connected = False

    def on_open(self, ws):
        self.connected = True
        print(f"[+] Terhubung ke {SERVER_URL}/{DEVICE_ID}")
        self.start_heartbeat()

    def on_message(self, ws, raw):
        try:
            data = json.loads(raw)
            if data.get("type") == "notify":
                show_notification(data.get("message", ""))
        except Exception as e:
            print(f"[!] Error pesan: {e}")

    def on_error(self, ws, err):
        print(f"[!] Error: {err}")
        self.connected = False

    def on_close(self, ws, code, msg):
        print(f"[-] Koneksi terputus. Mencoba ulang dalam 5 detik...")
        self.connected = False
        time.sleep(5)
        self.run()

    def start_heartbeat(self):
        def loop():
            while self.connected:
                try:
                    status = collect_status()
                    self.ws.send(json.dumps(status))
                    print(f"[>] Status terkirim — BAT:{status['battery']}% RAM:{status['ram']}%")
                except Exception as e:
                    print(f"[!] Gagal kirim: {e}")
                    break
                time.sleep(5)
        threading.Thread(target=loop, daemon=True).start()

    def run(self):
        url = f"{SERVER_URL}/{DEVICE_ID}"
        self.ws = websocket.WebSocketApp(
            url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close,
        )
        self.ws.run_forever()

if __name__ == "__main__":
    print("=== Android Admin Agent ===")
    print(f"Server : {SERVER_URL}")
    print(f"Device : {DEVICE_ID}")
    print("===========================")
    AdminAgent().run()
