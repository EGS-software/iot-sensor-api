import json
import os
import time
import urllib.error
import urllib.request
from sensors import SENSORS, generate_reading

API_URL = os.getenv("SENSOR_API_URL", "http://localhost:8000/api/sensor/data")
INTERVAL_SECONDS = float(os.getenv("SIMULATOR_INTERVAL", "3.0"))


def send_reading(payload: dict[str, object]) -> tuple[bool, str]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            status = response.status
            body = response.read().decode("utf-8")
            return 200 <= status < 300, f"HTTP {status}: {body}"
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        return False, f"HTTP {exc.code}: {error_body}"
    except urllib.error.URLError as exc:
        return False, f"Falha de conexão ({exc.reason})"


def main() -> None:
    print(f"Iniciando simulador -> {API_URL} (intervalo: {INTERVAL_SECONDS}s)")
    print("Pressione Ctrl+C para encerrar.\n")

    try:
        while True:
            for sensor in SENSORS:
                reading = generate_reading(sensor)
                ok, info = send_reading(reading)
                status_label = "OK" if ok else "ERRO"
                print(
                    f"[{status_label}] {reading['sensorId']} ({reading['type']}) "
                    f"value={reading['value']} ts={reading['timestamp']} -> {info}"
                )
            time.sleep(INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\nSimulador encerrado pelo usuário.")


if __name__ == "__main__":
    main()