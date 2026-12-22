# Copyright 2026 NVIDIA CORPORATION
# SPDX-License-Identifier: Apache-2.0

"""Generate the self-hosted Renovate policy for the calling repository."""

import json
import os
import subprocess

from weekly_patch_release import supported_versions


TOOLS = {
    "ADDLICENSE": "google/addlicense",
    "CHANGIE": "miniscruff/changie",
    "GOLANGCI_LINT": "golangci/golangci-lint",
    "CONTROLLER_TOOLS": "kubernetes-sigs/controller-tools",
    "MOCKGEN": "uber-go/mock",
    "KUSTOMIZE": "kubernetes-sigs/kustomize",
}


def make_tool(name, repo):
    manager = {
        "customType": "regex",
        "managerFilePatterns": ["Makefile", "build/makefile/*.mk"],
        "matchStrings": [
            rf"(?:^|\n){name}_VERSION[ \t]*\??=[ \t]*(?<currentValue>v\d+\.\d+\.\d+)"
        ],
        "datasourceTemplate": "github-releases",
        "depNameTemplate": repo,
    }
    if name == "KUSTOMIZE":
        manager["extractVersionTemplate"] = "^kustomize/(?<version>v.+)$"
    return manager


def config(repository, support, branches):
    if "main" not in branches:
        raise ValueError("Expected a main branch")
    releases = [v for v in supported_versions(support) if v in branches]
    return {
        "repositories": [repository],
        "baseBranchPatterns": ["main", *releases],
        "onboarding": False,
        "requireConfig": "ignored",
        "extends": [":gitSignOff"],
        "draftPR": True,
        # A single weekly run must be able to open patches for every supported branch.
        "prHourlyLimit": 0,
        "labels": ["dependencies"],
        "semanticCommits": "enabled",
        "semanticCommitType": "build",
        "semanticCommitScope": "deps",
        "enabledManagers": ["gomod", "custom.regex"],
        "customManagers": [
            {
                "customType": "regex",
                "managerFilePatterns": [
                    "/(^|/)Dockerfile$/",
                    "build/makefile/golang.mk",
                    ".github/{workflows,actions}/**/*.{yaml,yml}",
                ],
                "matchStrings": [
                    r"""(?:FROM golang:|GO_VERSION\s*\??=\s*|go-version:\s*['"]?)(?<currentValue>\d+\.\d+\.\d+)""",
                    # KRM passes the toolchain version through a composite action input.
                    r"""go_version:\s+(?:description:[^\n]+\s+)?(?:required: false\s+)?default:\s*['"]?(?<currentValue>\d+\.\d+\.\d+)""",
                ],
                "depNameTemplate": "go",
                "datasourceTemplate": "golang-version",
            },
            *(make_tool(name, repo) for name, repo in TOOLS.items()),
        ],
        "packageRules": [
            # Only the Go directive and toolchain, never routine library upgrades.
            {"matchManagers": ["gomod"], "enabled": False},
            {
                "matchDatasources": ["golang-version"],
                "enabled": True,
                "rangeStrategy": "bump",
                "separateMinorPatch": True,
                "groupName": "Go toolchain",
            },
            {
                "matchDatasources": ["github-releases"],
                "groupName": "Build tools",
            },
            {
                "matchBaseBranches": ["!main"],
                "matchDatasources": ["github-releases"],
                "enabled": False,
            },
            {
                "matchBaseBranches": ["!main"],
                "matchDatasources": ["golang-version"],
                "matchUpdateTypes": ["major", "minor"],
                "enabled": False,
            },
        ],
    }


def api(*args):
    return subprocess.check_output(["gh", "api", *args], text=True)


if __name__ == "__main__":
    repo = os.environ["GITHUB_REPOSITORY"]
    # Always use the live policy, even when a caller pins an older workflow.
    support = api("repos/kai-scheduler/KAI-Scheduler/contents/SUPPORT.md?ref=main",
                  "-H", "Accept: application/vnd.github.raw+json")
    branches = api("--paginate", f"repos/{repo}/branches?per_page=100", "--jq", ".[].name")
    print(json.dumps(config(repo, support, branches.splitlines()), indent=2))
