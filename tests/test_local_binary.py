import unittest
from unittest import mock

from browserstack.local_binary import LocalBinary

ALPINE_OS_RELEASE = 'NAME="Alpine Linux"\nID=alpine\nVERSION_ID=3.20.0\n'
UBUNTU_OS_RELEASE = 'PRETTY_NAME="Ubuntu 24.04 LTS"\nNAME="Ubuntu"\nID=ubuntu\n'


class TestIsAlpine(unittest.TestCase):
  def setUp(self):
    # Skip __init__, which makes a network call to fetch the download URL.
    self.binary = LocalBinary.__new__(LocalBinary)

  def test_alpine(self):
    with mock.patch('builtins.open', mock.mock_open(read_data=ALPINE_OS_RELEASE)):
      self.assertTrue(self.binary.is_alpine())

  def test_not_alpine(self):
    with mock.patch('builtins.open', mock.mock_open(read_data=UBUNTU_OS_RELEASE)):
      self.assertFalse(self.binary.is_alpine())

  def test_no_name_line(self):
    with mock.patch('builtins.open', mock.mock_open(read_data='ID=custom\n')):
      self.assertFalse(self.binary.is_alpine())

  def test_missing_os_release(self):
    with mock.patch('builtins.open', side_effect=FileNotFoundError):
      self.assertFalse(self.binary.is_alpine())

  def test_unreadable_os_release(self):
    with mock.patch('builtins.open', side_effect=PermissionError):
      self.assertFalse(self.binary.is_alpine())


class TestLinuxBinaryPath(unittest.TestCase):
  @mock.patch.object(LocalBinary, 'fetch_source_url', return_value='https://example.com')
  @mock.patch('browserstack.local_binary.platform.machine', return_value='x86_64')
  @mock.patch('browserstack.local_binary.platform.system', return_value='Linux')
  def test_init_without_os_release(self, *_):
    with mock.patch('builtins.open', side_effect=FileNotFoundError):
      binary = LocalBinary('key')
    self.assertIn(binary.http_path, (
      'https://example.com/BrowserStackLocal-linux-x64',
      'https://example.com/BrowserStackLocal-linux-ia32',
    ))


if __name__ == '__main__':
  unittest.main()
