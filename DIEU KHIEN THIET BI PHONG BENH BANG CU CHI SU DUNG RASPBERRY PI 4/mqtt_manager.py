# mqtt_manager.py
import time
import paho.mqtt.client as mqtt


class MQTTManager:
    def __init__(self, host="localhost", port=1883, client_id="gesture_ui_pc", username=None, password=None):
        self.client = mqtt.Client(client_id=client_id, protocol=mqtt.MQTTv311)
        if username and password:
            self.client.username_pw_set(username=username, password=password)

        self.client.will_set("gesture/status", payload="offline", qos=1, retain=True)
        self.client.connect(host, port, keepalive=300)

 
    def read_retained(self, topics, timeout=1.5):
        result = {}

        def on_message(client, userdata, msg):
            result[msg.topic] = msg.payload.decode().strip()

        self.client.on_message = on_message
        for t in topics:
            self.client.subscribe(t)
        t0 = time.time()
        while time.time() - t0 < timeout:
            self.client.loop(timeout=0.1)
        for t in topics:
            self.client.unsubscribe(t)
        return result

    def publish_device_state(self, base_topic, device_label, is_on):
        topic = f"{base_topic}/{device_label.lower()}/control"
        payload = "ON" if is_on else "OFF"
        now = time.strftime("%H:%M:%S", time.localtime())
        print(f"[MQTT]-> {topic}: {payload} -> {now}")
        self.client.publish(topic, payload, qos=1, retain=True)

    def close(self):
        try:
            self.client.disconnect()
        except:
            pass
