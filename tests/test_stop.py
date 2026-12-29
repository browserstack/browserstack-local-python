import subprocess
import sys
import time
import unittest
from unittest.mock import patch

from browserstack.local import Local


class TestStop(unittest.TestCase):
    def setUp(self):
        self.local = Local(key='offline-test-key')

    def test_stop_waits_for_normal_completion(self):
        command = [sys.executable, '-c', 'print("stopped")']
        with patch.object(self.local, '_generate_stop_cmd', return_value=command), \
             patch('browserstack.local.subprocess.Popen', wraps=subprocess.Popen) as popen:
            self.assertIsNone(self.local.stop())
        self.assertEqual(popen.call_args[1]['stdout'], subprocess.DEVNULL)
        self.assertEqual(popen.call_args[1]['stderr'], subprocess.DEVNULL)

    def test_stop_times_out_and_reaps_child(self):
        # A real stop helper that doesn't exit until well after our test timeout.
        command = [sys.executable, '-c', 'import time; time.sleep(3)']
        children = []
        original_popen = subprocess.Popen

        def track_child(*args, **kwargs):
            process = original_popen(*args, **kwargs)
            children.append(process)
            return process

        start = time.monotonic()
        with patch.object(self.local, '_generate_stop_cmd', return_value=command), \
             patch('browserstack.local.STOP_TIMEOUT_SECONDS', 0.2, create=True), \
             patch('browserstack.local.subprocess.Popen', side_effect=track_child):
            with self.assertLogs('browserstack.local', level='WARNING') as logs:
                self.assertIsNone(self.local.stop())
        self.assertLess(time.monotonic() - start, 2)
        self.assertEqual(len(children), 1)
        self.assertIsNotNone(children[0].poll())
        self.assertIn('timed out', logs.output[0])
        self.assertNotIn('offline-test-key', logs.output[0])

    def test_stop_retains_best_effort_behavior_on_launch_failure(self):
        with patch.object(self.local, '_generate_stop_cmd', return_value=['missing-binary']), \
             patch('browserstack.local.subprocess.Popen', side_effect=OSError('not found')):
            self.assertIsNone(self.local.stop())
