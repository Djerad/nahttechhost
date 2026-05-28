import time
import requests
import subprocess
import os

# ===== Config =====
SERVER_HOST = os.environ.get('SERVER_HOST', 'http://10.116.59.45:8000')
SERVER_URL = f"{SERVER_HOST}/api/sensors/receive/"
HIVE_API_URL = f"{SERVER_HOST}/api/admin/"
HIVE_ID = 1  # Your hive ID
IMAGE_PATH = "/tmp/sensor_image.jpg"
REQUEST_TIMEOUT = 5

# ===== Capture image =====
def capture_image():
    try:
        # Use rpicam-still to capture image
        result = subprocess.run(
            ["rpicam-still", "-o", IMAGE_PATH, "--timeout", "1000"],
            check=True,
            capture_output=True,
            text=True,
        )
        return IMAGE_PATH
    except subprocess.CalledProcessError as exc:
        print("⚠️ Failed to capture image")
        print(f"stderr: {exc.stderr.strip()}")
        return None

# ===== Send image only =====
def send_image(hive_id, image_path):
    try:
        payload = {
            "hive_id": hive_id,
            "temperature": None,
            "humidity": None,
            "temperature_2": None,
            "humidity_2": None,
            "gas_detected": False,
            "motion_detected": False,
        }
        files = {}
        if image_path and os.path.exists(image_path):
            files['image'] = open(image_path, 'rb')

        response = requests.post(SERVER_URL, data=payload, files=files, timeout=10)
        if response.status_code == 201:
            print("✅ Image sent successfully")
        else:
            print(f"⚠️ Server error {response.status_code}: {response.text}")
    except requests.exceptions.RequestException as exc:
        print(f"❌ Failed to send image: {exc}")
    finally:
        if 'image' in files:
            files['image'].close()
            os.remove(image_path)  # Clean up the image file

# ===== Check for image capture request =====
def check_image_request(hive_id):
    try:
        response = requests.get(f"{HIVE_API_URL}{hive_id}/check-capture/", timeout=REQUEST_TIMEOUT)
        if response.status_code == 200:
            data = response.json()
            capture_flag = data.get('capture_image', False)
            print(f"🔍 Checked flag: {capture_flag}")
            return capture_flag
        else:
            print(f"⚠️ Check request failed: {response.status_code} {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Check request error: {e}")
    return False

# ===== Reset image capture flag =====
def reset_image_request(hive_id):
    try:
        response = requests.post(f"{HIVE_API_URL}{hive_id}/check-capture/", timeout=REQUEST_TIMEOUT)
        if response.status_code != 200:
            print(f"⚠️ Flag reset failed: {response.status_code} {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Reset request error: {e}")

if __name__ == '__main__':
    print(f"=== Starting Raspberry Pi image capture service (Hive {HIVE_ID}) ===")
    try:
        check_count = 0
        while True:
            # Check for image capture request from app
            if check_image_request(HIVE_ID):
                print("📸 Image capture requested!")
                image_path = capture_image()
                if image_path:
                    send_image(HIVE_ID, image_path)
                    reset_image_request(HIVE_ID)
                    print("✅ Image sent and flag reset")
                else:
                    print("❌ Failed to capture image")

            check_count += 1
            if check_count % 10 == 0:  # Print status every 10 seconds
                print(f"⏰ Still running... (checked {check_count} times)")

            time.sleep(1)  # Check every second

    except KeyboardInterrupt:
        print("Stopped")