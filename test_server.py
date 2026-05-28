import time
import requests
import board
import adafruit_dht
from gpiozero import DigitalInputDevice, MotionSensor

# ===== Config =====
SERVER_URL = "http://10.116.59.45:8000/api/sensors/receive/"
HIVE_ID = 1  # Your hive ID

# ===== Sensors =====
dht1 = adafruit_dht.DHT11(board.D17)
dht2 = adafruit_dht.DHT22(board.D22)
mq = DigitalInputDevice(27)
pir = MotionSensor(18)

# ===== Send sensor data =====
def send_to_server(hive_id, temp1, hum1, temp2, hum2, gas, motion):
    try:
        payload = {
            "hive_id": hive_id,
            "temperature": temp1,
            "humidity": hum1,
            "temperature_2": temp2,
            "humidity_2": hum2,
            "gas_detected": gas,
            "motion_detected": motion,
        }
        response = requests.post(SERVER_URL, data=payload, timeout=10)
        if response.status_code == 201:
            print("✅ Data sent successfully")
        else:
            print(f"⚠️ Server error {response.status_code}: {response.text}")
    except requests.exceptions.RequestException as exc:
        print(f"❌ Failed to send data: {exc}")




if __name__ == '__main__':
    print(f"=== Starting Raspberry Pi sensor client (Hive {HIVE_ID}) ===")

    try:
        while True:
            temp1, hum1 = None, None
            temp2, hum2 = None, None
            try:
                temp1 = dht1.temperature
                hum1 = dht1.humidity
                print(f"🌡️ DHT1 Temp: {temp1}°C | 💧 DHT1 Humidity: {hum1}%")
            except RuntimeError:
                print("⚠️ DHT1 reading error")

            try:
                temp2 = dht2.temperature
                hum2 = dht2.humidity
                print(f"🌡️ DHT2 Temp: {temp2}°C | 💧 DHT2 Humidity: {hum2}%")
            except RuntimeError:
                print("⚠️ DHT2 reading error")

            gas = mq.value == 0
            motion = pir.motion_detected
            print("☢️ MQ-135:", "⚠️ Gas detected!" if gas else "✅ Air clean")
            print("🚶 PIR:", "🚨 Motion!" if motion else "No motion")

            # Send sensor data only
            send_to_server(HIVE_ID, temp1, hum1, temp2, hum2, gas, motion)
            
            print("----------------------")
            time.sleep(2)

    except KeyboardInterrupt:
        print("Stopped")
        try:
            dht1.exit()
        except Exception:
            pass
        try:
            dht2.exit()
        except Exception:
            pass
