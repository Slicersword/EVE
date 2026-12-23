import http.client, json, os, tempfile, unittest
from pathlib import Path
from eve3 import intents
from eve3.behavior import Behavior, Context
from eve3.home.store import HomeStore
from eve3.motion import Drive
from eve3.server import serve
from tests.helpers import Clock, FakeHub, FakeLink, cfg_with, good_frame


class IntentTests(unittest.TestCase):
    def test_stop_word_inside_a_request(self):
        for text, name in (("remind me in 5 minutes to stop the stove", "remind"),
                           ("remember that the bus stop is near the bank", "remember"),
                           ("मुझे 5 मिनट में बस पकड़ना याद दिला", "remind")):
            self.assertEqual(intents.parse(text).name, name, text)

    def test_stop_still_stops(self):
        for text in ("stop", "stop the timer", "please stop", "रुको", "i said stop", "stop remind me later", "timer stop", "reminder ruko"):
            self.assertEqual(intents.parse(text).name, "stop", text)

    def test_compound_durations(self):
        intent = intents.parse("remind me in 1 hour and 30 minutes to take medicine")
        self.assertEqual(intent.args, {"seconds": 5400, "text": "take medicine"})
        self.assertEqual(intents.parse("set a timer for 1 minute 30 seconds").args["seconds"], 90)

    def test_cancel_one_and_all(self):
        self.assertEqual(intents.parse("cancel timer").name, "cancel_one")
        self.assertEqual(intents.parse("cancel all timers").name, "cancel_reminders")


class RefusalTests(unittest.TestCase):
    def test_refused_drive_is_reported(self):
        clock, link = Clock(), FakeLink()
        link.fail = RuntimeError("ERR,UNSAFE")

        class Gate:
            def drive_verdict(self, *args, **kwargs):
                return type("V", (), {"ok": True, "reason": ""})()

        drive = Drive(cfg_with(all=True), link, Gate(), FakeHub(good_frame(clock)), clock)
        ok, message = drive.move(100, 100, 1.0)
        self.assertFalse(ok)
        self.assertIn("ERR,UNSAFE", message)
        self.assertIsNone(drive.active)


class OtherTests(unittest.TestCase):
    def test_woken_eve_stays_awake(self):
        clock = Clock(100000.0)
        behavior = Behavior(cfg_with(), clock)
        behavior.sleeping = True
        behavior.wake(30)
        behavior.tick(Context(last_interaction=0.0))
        self.assertFalse(behavior.sleeping)
        clock.advance(31)
        behavior.tick(Context(last_interaction=0.0))
        self.assertTrue(behavior.sleeping)

    def test_refused_post_keeps_next_request_working(self):
        class Stub:
            token = "secret"
            def execute(self, *args, **kwargs):
                return True, "done"

        server = serve(Stub(), "127.0.0.1", 0)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        connection = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=5)
        self.addCleanup(connection.close)
        for token, status in (("wrong", 401), ("secret", 200)):
            connection.request("POST", "/api/command", json.dumps({"name": "stop"}), {"X-EVE-Token": token})
            response = connection.getresponse()
            response.read()
            self.assertEqual(response.status, status)

    def test_record_limit_is_per_kind(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = HomeStore(Path(tmp) / "h.db")
            try:
                for number in range(300):
                    store.save("message", {"n": number})
                self.assertGreater(store.save("recipe", {}), 0)
                with self.assertRaises(ValueError):
                    store.save("message", {})
            finally:
                store.close()


if __name__ == "__main__":
    unittest.main()
