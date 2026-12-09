# Copyright 2025 Canonical, Ltd.
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, version 3.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

import unittest
from unittest.mock import Mock, patch

from probert.network import UdevObserver, _compute_type


class TestUdevObserver(unittest.TestCase):
    def test_init(self):
        def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == "probert" and "nl80211" in fromlist:
                return Mock()
            return orig_import(name)

        orig_import = __import__

        with patch("builtins.__import__", side_effect=fake_import):
            observer = UdevObserver(with_wlan_listener=True)
            self.assertIsNotNone(observer.wlan_listener)

            observer = UdevObserver(with_wlan_listener=False)
            self.assertIsNone(observer.wlan_listener)


class TestComputeTypeInfiniband(unittest.TestCase):
    def _compute(self, entries):
        # entries: sysfs names present under /sys/class/net/<iface>/.
        # create_child is a regular (write-only) file, bonding a directory.
        def exists(path):
            return path.endswith("ib0") or path.split("/")[-1] in entries

        def isdir(path):
            return path.split("/")[-1] in entries and path.endswith("bonding")

        with (
            patch("os.path.exists", side_effect=exists),
            patch("os.path.isdir", side_effect=isdir),
            patch("os.path.isfile", return_value=False),
            patch("os.path.islink", return_value=False),
        ):
            return _compute_type("ib0", 32)

    def test_ipoib_parent(self):
        self.assertEqual("ib", self._compute({"create_child"}))

    def test_ipoib_child(self):
        self.assertEqual("ibchild", self._compute(set()))

    def test_ipoib_bond(self):
        self.assertEqual("bond", self._compute({"bonding"}))
