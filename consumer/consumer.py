# consumer/consumer.py
import json
import time
from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable, KafkaConnectionError
import requests

def create_kafka_consumer():
    """Intenta conectarse a Kafka hasta que esté disponible."""
    while True:
        try:
            consumer = KafkaConsumer(
                'iot-sensors',
                bootstrap_servers='kafka:9093',
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='iot-consumer-group',
                value_deserializer=lambda x: json.loads(x.decode('utf-8')),
                api_version='3.5',
                request_timeout_ms=20000,
                session_timeout_ms=15000,
                heartbeat_interval_ms=5000
            )
            print("✅ Conectado a Kafka")
            return consumer
        except (NoBrokersAvailable, KafkaConnectionError) as e:
            print(f"⏳ Kafka no está listo. Reintentando en 5 segundos... ({e})")
            time.sleep(5)
        except Exception as e:
            print(f"🚨 Error inesperado al conectar a Kafka: {e}")
            time.sleep(5)

def send_metrics_to_pushgateway(sensor_id, temperature, humidity):
    payload = (
        f'sensor_temperature{{sensor_id="{sensor_id}"}} {temperature}\n'
        f'sensor_humidity{{sensor_id="{sensor_id}"}} {humidity}\n'
    )

    url = f"http://pushgateway:9091/metrics/job/iot_sensors/sensor_id/{sensor_id}"

    try:
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code in [200, 202]:
            print(f"📤 Métricas enviadas para sensor {sensor_id}: temp={temperature}, hum={humidity}")
        else:
            print(f"❌ Pushgateway rechazó métricas ({response.status_code}): {response.text[:150]}")
    except Exception as e:
        print(f"🚨 Error al enviar a Pushgateway: {e}")
    """
    Envía métricas de temperatura y humedad al Pushgateway en formato Prometheus válido.
    """
    # Formato de texto plano de Prometheus (debe terminar con \n)
    payload = (
        f'sensor_temperature{{sensor_id="{sensor_id}"}} {temperature}\n'
        f'sensor_humidity{{sensor_id="{sensor_id}"}} {humidity}\n'
    )

    # URL del Pushgateway: job fijo + etiqueta sensor_id
    url = f"http://pushgateway:9091/metrics/job/iot_sensors/sensor_id/{sensor_id}"

    try:
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code in [200, 202]:
            print(f"📤 Métricas enviadas para sensor {sensor_id}: temp={temperature}, hum={humidity}")
        else:
            print(f"❌ Pushgateway rechazó métricas ({response.status_code}): {response.text[:150]}")
    except Exception as e:
        print(f"🚨 Error al enviar a Pushgateway: {e}")

# --- Inicio del consumidor ---
if __name__ == "__main__":
    print("🔌 Iniciando consumidor Kafka → Pushgateway...")
    consumer = create_kafka_consumer()
    print("👂 Escuchando mensajes del topic 'iot-sensors'...")

    for message in consumer:
        try:
            data = message.value
            sensor_id = data.get('sensor_id')
            temperature = data.get('temperature')
            humidity = data.get('humidity')

            if sensor_id and temperature is not None and humidity is not None:
                send_metrics_to_pushgateway(sensor_id, temperature, humidity)
            else:
                print(f"⚠️ Mensaje inválido o incompleto: {data}")

        except Exception as e:
            print(f"❌ Error procesando mensaje: {e}")