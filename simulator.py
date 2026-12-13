# ============================================================
#  WareTwin - Simulator Sensor
#  Pura-pura jadi sensor suhu & asap di tiap zona gudang.
#  Jalankan (setelah app.py menyala):  python simulator.py
# ============================================================
import random
import time

import requests

URL = "http://127.0.0.1:5000/api/sensor"
ZONA = [1, 2, 3, 4]  # id zona yang dikirimi data


def buat_data():
    """Sebagian besar kondisi aman, sesekali waspada atau bahaya."""
    r = random.random()
    if r < 0.80:      # aman
        return round(random.uniform(25, 34), 1), random.randint(80, 290)
    elif r < 0.95:    # waspada
        return round(random.uniform(35, 45), 1), random.randint(300, 590)
    else:             # bahaya
        return round(random.uniform(46, 60), 1), random.randint(610, 850)


print("Simulator berjalan. Tekan Ctrl + C untuk berhenti.\n")
while True:
    for zona_id in ZONA:
        suhu, asap = buat_data()
        try:
            r = requests.post(URL, json={"zona_id": zona_id, "suhu": suhu, "asap": asap}, timeout=5)
            print(f"Zona {zona_id} | suhu {suhu} C | asap {asap} ppm | {r.json().get('status')}")
        except requests.exceptions.ConnectionError:
            print("Gagal terhubung. Pastikan app.py sudah dijalankan.")
    print("-" * 45)
    time.sleep(3)
