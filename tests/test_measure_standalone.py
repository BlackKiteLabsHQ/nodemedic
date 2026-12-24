"""Focused tests for standalone process-memory measurements."""
import ctypes
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from scripts.measure_standalone import peak_child_rss_bytes


class PeakChildRssTests(unittest.TestCase):
    def test_linux_converts_process_specific_wait4_rusage_from_kib(self):
        process = SimpleNamespace(pid=1234)
        with patch.object(sys, "platform", "linux"):
            self.assertEqual(
                peak_child_rss_bytes(process, SimpleNamespace(ru_maxrss=321)),
                321 * 1024,
            )

    def test_linux_rejects_missing_process_specific_rusage(self):
        process = SimpleNamespace(pid=1234)
        with patch.object(sys, "platform", "linux"):
            with self.assertRaisesRegex(ValueError, "process-specific wait4"):
                peak_child_rss_bytes(process)

    def test_windows_uses_preopened_process_handle_without_reopening_or_closing(self):
        process = SimpleNamespace(pid=4321)
        kernel32 = Mock()
        psapi = Mock()

        def set_peak(_handle, counters_pointer, _size):
            counters_pointer._obj.PeakWorkingSetSize = 123456
            return 1

        psapi.GetProcessMemoryInfo.side_effect = set_peak
        with patch.object(sys, "platform", "win32"), patch.object(
            ctypes, "WinDLL", side_effect=[kernel32, psapi], create=True
        ):
            self.assertEqual(peak_child_rss_bytes(process, process_handle=88), 123456)
        kernel32.OpenProcess.assert_not_called()
        kernel32.CloseHandle.assert_not_called()

    def test_windows_reads_peak_working_set_and_closes_handle(self):
        process = SimpleNamespace(pid=4321)
        kernel32 = Mock()
        kernel32.OpenProcess.return_value = 77
        psapi = Mock()

        def set_peak(_handle, counters_pointer, _size):
            counters_pointer._obj.PeakWorkingSetSize = 987654
            return 1

        psapi.GetProcessMemoryInfo.side_effect = set_peak
        with patch.object(sys, "platform", "win32"), patch.object(
            ctypes, "WinDLL", side_effect=[kernel32, psapi], create=True
        ):
            self.assertEqual(peak_child_rss_bytes(process), 987654)
        kernel32.CloseHandle.assert_called_once_with(77)
        kernel32.OpenProcess.assert_called_once()


if __name__ == "__main__":
    unittest.main()
