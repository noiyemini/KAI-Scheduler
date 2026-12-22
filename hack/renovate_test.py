# Copyright 2026 NVIDIA CORPORATION
# SPDX-License-Identifier: Apache-2.0

import unittest

from renovate import config


SUPPORT = """## Support Matrix
| **v0.19** | Standard | - | - | **Active** |
| **v0.18** | LTS | - | - | **Maintenance** |
| **v0.17** | Standard | - | - | **End of Life** |
| **v0.16** | LTS | - | - | **Maintenance** |
"""


class RenovateTargetsTest(unittest.TestCase):
    def test_only_supported_branches_present_in_caller(self):
        repo = "kai-scheduler/kai-resource-management"
        result = config(repo, SUPPORT, ["v0.20", "main", "v0.19", "v0.17", "v0.16"])
        self.assertEqual(result["repositories"], [repo])
        self.assertEqual(result["baseBranchPatterns"], ["main", "v0.19", "v0.16"])

    def test_main_only_when_caller_has_no_releases(self):
        result = config("owner/fork", SUPPORT, ["main", "feature"])
        self.assertEqual(result["baseBranchPatterns"], ["main"])

    def test_missing_main_aborts_instead_of_using_another_branch(self):
        with self.assertRaises(ValueError):
            config("owner/fork", SUPPORT, ["v0.19"])
