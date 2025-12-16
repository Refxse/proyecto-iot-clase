# producer/producer.py
import json
import random
import time
from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable

def create_producer():
    while True:
        try:
            producer = KafkaProducer(
                bootstrap_servers='kafka:9093',
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                api_version='3.5'  # ← Especifica la versión para evitar negociación
            )
            print("✅ Conectado a Kafka")
            return producer
        except NoBrokersAvailable:
            print("⏳ Kafka no está listo. Reintentando en 3 segundos...")
            time.sleep(3)

producer = create_producer()
topic = 'iot-sensors'

while True:
    data = {
        "sensor_id": f"sensor_{random.randint(1, 5)}",
        "temperature": round(random.uniform(20.0, 30.0), 2),
        "humidity": round(random.uniform(40.0, 60.0), 2),
        "timestamp": int(time.time())
    }
    try:
        producer.send(topic, data)
        print(f"📤 Enviado: {data}")
    except Exception as e:
        print(f"❌ Error al enviar: {e}")
    time.sleep(1)