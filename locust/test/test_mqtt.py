import unittest
from unittest import mock

import pytest

pytest.importorskip("paho.mqtt.client")

from locust.contrib.mqtt import MqttClient
from locust.env import Environment

import paho.mqtt.client as mqtt
from paho.mqtt.subscribeoptions import SubscribeOptions


class TestMqttClientSubscribe(unittest.TestCase):
    def test_request_is_named_after_the_topic_and_qos_subscribed_to(self):
        environment = Environment()
        names = []

        def on_request(**kwargs):
            names.append(kwargs["name"])

        environment.events.request.add_listener(on_request)
        client = MqttClient(environment=environment)
        calls = [
            (("my/topic", 1), {}),
            ((("my/topic", 1),), {}),
            (([("my/topic", 1), ("other/topic", 0)],), {}),
            ((("my/topic", SubscribeOptions(qos=1)),), {}),
            (("my/topic",), {"options": SubscribeOptions(qos=1)}),
        ]

        for args, kwargs in calls:
            with self.subTest(args=args, kwargs=kwargs):
                names.clear()
                with mock.patch.object(mqtt.Client, "subscribe", return_value=(mqtt.MQTT_ERR_SUCCESS, 1)):
                    client.subscribe(*args, **kwargs)
                client.on_subscribe(client, None, 1, [1])
                self.assertEqual(["subscribe:1:my/topic"], names)
