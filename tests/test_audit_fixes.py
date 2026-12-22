"""Regression tests for the December 2026 audit: open space, reminders, wake word and guarded settings."""
import sys
import tempfile
import time
import unittest
from pathlib import Path

from eve3 import intents, sensors
from eve3.memory import Memory
from eve3.power import PowerSession
from eve3.runtime import Runtime
from eve3.safety import SafetyGate
from eve3.scheduler import Scheduler
from tests.helpers import Clock, FakeLink, cfg_with, good_frame

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import evecfg


class Quiet:
    enabled, speaking, last_error = True, False, ''

    def __init__(self): self.said = []
    def start(self): pass
    def stop(self): pass

    def say(self, text, lang='en', on_done=None):
        self.said.append(text)
        return True


class Device:
    def __init__(self, value): self.value = value
    def start(self): pass
    def sample(self): return self.value
    def close(self): pass


class RangeTests(unittest.TestCase):
    def test_open_space_is_clear_but_bad_replies_are_not(self):
        for raw in (1000, 1500, 8190, 8191):
            self.assertEqual(sensors.range_reading(raw), 1000.0, raw)
        self.assertEqual(sensors.range_reading(250), 250.0)
        for raw in (0, 29, -1, float('nan'), float('inf')):
            self.assertIsNone(sensors.range_reading(raw), raw)

    def test_array_reports_all_three_channels(self):
        class Sensor:
            def __init__(self, value): self.range = value
        array = sensors.ToFArray()
        array.sensors = [Sensor(8190), Sensor(100), Sensor(0)]
        self.assertEqual(array.sample(), (1000.0, 100.0, None))

    def test_reverse_also_checks_the_rear_sensor(self):
        clock = Clock()
        cfg = cfg_with(all=True)
        session = PowerSession(cfg, throttled=lambda: 0, clock=clock)
        session.start(5)
        gate = SafetyGate(cfg, session, clock=clock)
        frame = good_frame(clock, tof_mm=(500.0, 500.0, 100.0))
        self.assertTrue(gate.drive_verdict(frame, FakeLink()).ok)
        self.assertEqual(gate.drive_verdict(frame, FakeLink(), rear=True).reason, 'obstacle behind')


class ClockReminderTests(unittest.TestCase):
    def check(self, sentence, **expected):
        got = intents.parse(sentence)
        self.assertIsNotNone(got, sentence)
        self.assertEqual(got.name, 'remind_at', sentence)
        for key, value in expected.items():
            self.assertEqual(got.args[key], value, (sentence, key))

    def test_three_languages(self):
        self.check('remind me at 6 pm to take medicine', hour=18, minute=0, daily=False, either=False,
                   text='take medicine')
        self.check('remind me every day at 8:30 am to water plants', hour=8, minute=30, daily=True,
                   text='water plants')
        self.check('remind me every morning at 8 to walk', hour=8, daily=True, text='walk')
        self.check('remind me tomorrow at 7 p.m. to call', hour=19, tomorrow=True, text='call')
        self.check('रोज सुबह ८ बजे दवाई की याद दिलाना', hour=8, daily=True)
        self.check('उद्या संध्याकाळी 6 वाजता आठवण कर औषध', hour=18, tomorrow=True, text='औषध')
        self.check('remind me at 6 to stretch', hour=6, either=True)

    def test_durations_and_bad_times(self):
        self.assertEqual(intents.parse('remind me in 5 minutes to call').name, 'remind')
        for sentence in ('remind me at 25:00', 'remind me every 10 minutes', 'remind me tomorrow'):
            self.assertEqual(intents.parse(sentence).name, 'remind_unclear', sentence)

    def test_scheduler_picks_the_intended_time(self):
        clock = Clock(1_700_000_000.0)                       # 22:13:20 UTC
        scheduler = Scheduler(Memory(':memory:'), clock=clock, utc_offset_minutes=0)
        self.assertEqual(scheduler.add_at(8, 0, 'a', either=True), (True, '08:00'))
        self.assertEqual(scheduler.add_at(11, 0, 'b', either=True), (True, '23:00'))
        self.assertEqual(scheduler.add_at(2, 0, 'c', either=True, tomorrow=True), (True, '14:00'))
        self.assertFalse(scheduler.add_at(24, 0, 'x')[0])

    def test_daily_reminder_moves_on_and_can_be_cancelled(self):
        memory = Memory(':memory:')
        ident = memory.add_reminder(100, 'pill', 86400)
        memory.mark_announced(memory.next_due(150), now=150)
        self.assertIsNone(memory.next_due(150))
        self.assertEqual(memory.pending_reminders(),
                         [{'id': ident, 'due': 86500.0, 'text': 'pill (every day)', 'announced': False, 'daily': True}])
        self.assertTrue(memory.cancel_reminder(ident))
        self.assertEqual(memory.pending_reminders(), [])


class RuntimeFixTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        cfg = cfg_with()
        cfg['_root'] = temp.name
        cfg['touch']['enabled'] = False
        self.voice = Quiet()
        self.rt = Runtime(cfg, opener=lambda: None, tof=Device((600.0,) * 3), imu=Device(1.0),
                          throttled=lambda: 0, speaker=self.voice, memory=Memory(':memory:'))
        self.addCleanup(self.rt.memory.close)
        self.addCleanup(self.rt.home.stop)

    def test_overheard_stop_does_not_open_the_conversation(self):
        self.rt._heard('we waited at the bus stop')
        self.assertEqual(self.rt._awake_until, 0.0)
        self.voice.said.clear()
        self.rt._heard('what time is it')
        self.assertEqual(self.voice.said, [])

    def test_only_understood_speech_extends_the_conversation(self):
        self.rt._heard('eve what time is it')
        until = self.rt._awake_until
        self.assertGreater(until, time.monotonic())
        self.rt._heard('the weather has been odd lately')
        self.assertEqual(self.rt._awake_until, until)

    def test_typed_chat_does_not_open_the_microphone_window(self):
        self.rt.converse('what time is it')
        self.assertEqual(self.rt._awake_until, 0.0)

    def test_owner_commands_count_as_activity(self):
        self.rt.last_interaction = 0.0
        self.rt.execute('drive', {'left': 50, 'right': 50})
        self.assertGreater(self.rt.last_interaction, 0.0)

    def test_clock_reminder_from_chat_and_command(self):
        self.assertIn('18:00', self.rt.converse('remind me at 6 pm to take medicine')['reply'])
        self.assertEqual(self.rt.execute('remind_at', {'hour': 9, 'text': 'tea', 'daily': True}), (True, '09:00'))
        self.assertEqual(len(self.rt.memory.pending_reminders()), 2)


class GuardedSettingTests(unittest.TestCase):
    def test_motion_and_calibration_settings_cannot_be_typed_in(self):
        for path, value in (('drive.reverse_allowed', 'true'), ('drive.pivot_allowed', 'true'),
                            ('sensors.cliff_calibration.calibrated', 'true'),
                            ('commissioning.drive_verified', 'true')):
            with self.subTest(path=path), self.assertRaises(SystemExit):
                evecfg.main(['set', path, value])


if __name__ == '__main__':
    unittest.main()
