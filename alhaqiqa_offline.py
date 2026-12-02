import os
import json
import time
import subprocess
from datetime import datetime

BASE_DIR = "/sdcard/Download/Alhaqiqa_Records"
os.makedirs(BASE_DIR, exist_ok=True)

def get_location():
    try:
        result = subprocess.run(
            ["termux-location", "-p", "gps", "-r", "once"],
            capture_output=True, text=True, timeout=15
        )
        if result.stdout:
            data = json.loads(result.stdout)
            lat = data.get("latitude")
            lon = data.get("longitude")
            return {
                "latitude": lat,
                "longitude": lon,
                "accuracy_m": data.get("accuracy"),
                "maps_link": f"https://maps.google.com/?q={lat},{lon}"
            }
    except Exception as e:
        return {"error": str(e)}
    return {"error": "No GPS signal"}

def record_cycle():
    now = datetime.now()
    date_folder = os.path.join(BASE_DIR, now.strftime("%Y-%m-%d"))
    os.makedirs(date_folder, exist_ok=True)

    timestamp = now.strftime("%H-%M-%S")
    audio_file = os.path.join(date_folder, f"audio_{timestamp}.m4a")
    log_file = os.path.join(date_folder, f"log_{timestamp}.json")

    print(f"[{now.strftime('%H:%M:%S')}] بدء التسجيل...")

    subprocess.run([
        "termux-microphone-record",
        "-f", audio_file,
        "-l", "55",
        "-e", "aac"
    ])

    loc = get_location()

    record_data = {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "audio_file": os.path.basename(audio_file),
        "location": loc
    }

    with open(log_file, "w", encoding="utf-8") as f:
        json.dump(record_data, f, ensure_ascii=False, indent=4)

    print(f"✅ تم حفظ الموقع والصوت: {timestamp}")

if __name__ == "__main__":
    subprocess.run(["termux-wake-lock"])
    print("🚀 البرنامج خدام في الخلفية... للإيقاف اضغط CTRL + C")
    try:
        while True:
            record_cycle()
            time.sleep(60)
    except KeyboardInterrupt:
        subprocess.run(["termux-microphone-record", "-q"])
        subprocess.run(["termux-wake-unlock"])
        print("\n🛑 تم إيقاف التسجيل بأمان.")
