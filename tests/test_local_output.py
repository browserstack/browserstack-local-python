import os, shutil, stat, sys, tempfile, unittest
from browserstack.local import Local, BrowserStackLocalError

# Drives Local.start() with a stub binary (a shell script), so no access key
# or network is needed. The stub answers `--version` like the real binary and
# prints the given payload for the start command.
@unittest.skipIf(sys.platform.startswith('win'), 'stub binary is a shell script')
class TestLocalStartOutput(unittest.TestCase):
  def setUp(self):
    self.tmpdir = tempfile.mkdtemp()

  def tearDown(self):
    shutil.rmtree(self.tmpdir)

  def start_with_payload(self, payload):
    binary = os.path.join(self.tmpdir, 'BrowserStackLocal')
    with open(binary, 'w') as f:
      f.write('#!/bin/sh\n'
              'if [ "$1" = "--version" ]; then echo "BrowserStack Local version 8.9"; exit 0; fi\n'
              "echo '" + payload + "'\n")
    os.chmod(binary, os.stat(binary).st_mode | stat.S_IXUSR)
    local = Local('dummy-key')
    local.start(binarypath=binary, logfile=os.path.join(self.tmpdir, 'local.log'))
    return local

  def test_connected_payload_sets_pid(self):
    local = self.start_with_payload('{"state":"connected","pid":1234,"message":{"message":"Connected"}}')
    self.assertEqual(local.pid, 1234)

  def test_nested_message_is_surfaced(self):
    with self.assertRaisesRegex(BrowserStackLocalError, '^Invalid key$'):
      self.start_with_payload('{"state":"disconnected","message":{"message":"Invalid key"}}')

  def test_plain_string_message_is_surfaced(self):
    with self.assertRaisesRegex(BrowserStackLocalError, '^Invalid key$'):
      self.start_with_payload('{"state":"disconnected","message":"Invalid key"}')

  def test_payload_without_message_raises_local_error(self):
    with self.assertRaisesRegex(BrowserStackLocalError, 'Failed to start BrowserStack Local'):
      self.start_with_payload('{"state":"disconnected"}')

if __name__ == '__main__':
  unittest.main()
