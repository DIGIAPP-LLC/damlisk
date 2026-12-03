# Copyright 2026 DIGIAPP LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json

import pytest
from click.testing import CliRunner

from damlisk.cli.main import cli
from damlisk.lf.dar import Dar
from tests.conftest import AMULET_DAR, BOOL_DAR, CTRL_DAR

EXCLUDED = ",".join(
    [
        "missing-amount-check",
        "unused-template-field",
        "divide-before-multiply",
        "aborting-choice",
        "unprotected-archive",
        "missing-ensure",
        "over-disclosure",
        "unsafe-primitive",
        "stuck-asset",
        "delegated-authority-leak",
        "time-dependence",
        "ledger-op-in-loop",
        "unbounded-input-loop",
    ]
)


@pytest.mark.parametrize(
    "args,code,expected",
    [
        (["scan", str(BOOL_DAR)], 0, "6 finding(s)."),
        (["scan", str(BOOL_DAR), "--fail-on", "medium"], 1, "boolean-cst Main.daml:10"),
        (["scan", str(BOOL_DAR), "--fail-on", "high"], 0, "condition is always True"),
        (
            ["scan", str(BOOL_DAR), "--exclude", "boolean-cst,missing-amount-check,missing-ensure"],
            0,
            "No findings.",
        ),
        (["scan", str(BOOL_DAR), "--detect", "nope"], 2, "unknown detector(s): nope"),
        (["scan", str(AMULET_DAR)], 0, "116 finding(s)."),
        (["scan", str(AMULET_DAR), "--exclude", EXCLUDED], 0, "No findings."),
        (["info", str(AMULET_DAR)], 0, "interface instances: 23"),
        (["list-detectors"], 0, "boolean-cst"),
        (["list-detectors"], 0, "boolean-equal"),
        (["scan", str(CTRL_DAR), "--fail-on", "high"], 1, "controller-from-argument"),
        ([], 0, "Usage:"),
    ],
    ids=[
        "scan",
        "fail-on-medium",
        "fail-on-high",
        "exclude",
        "unknown-detector",
        "splice-dar",
        "splice-dar-clean",
        "info",
        "list",
        "list-boolean-equal",
        "fail-on-high-controller",
        "help",
    ],
)
def test_cli(args, code, expected):
    result = CliRunner().invoke(cli, args)

    assert result.exit_code == code
    assert expected in result.output


@pytest.mark.parametrize("flag", ["--json", "--pretty-json"])
def test_scan_json(flag):
    result = CliRunner().invoke(cli, ["scan", str(BOOL_DAR), "--detect", "boolean-cst", flag])
    data = json.loads(result.output)

    assert result.exit_code == 0
    assert len(data["findings"]) == 4
    assert {f["check"] for f in data["findings"]} == {"boolean-cst"}
    assert all(len(f["fingerprint"]) == 64 for f in data["findings"])


@pytest.mark.parametrize("traceback,code", [(False, 2), (True, 1)])
def test_scan_reports_bad_dar(tmp_path, traceback, code):
    bad = tmp_path / "bad.dar"
    bad.write_bytes(b"not a zip")
    args = ["scan", str(bad), *(["--traceback"] if traceback else [])]

    assert CliRunner().invoke(cli, args).exit_code == code


@pytest.mark.parametrize("siblings", [[], ["--siblings"]], ids=["main-only", "siblings"])
def test_scan_siblings(siblings):
    args = ["scan", str(AMULET_DAR), "--json", *siblings]
    data = json.loads(CliRunner().invoke(cli, args).output)
    packages = {f["package"] for f in data["findings"]}

    assert "splice-amulet" in packages
    assert (len(packages) > 1) == bool(siblings)


def test_siblings_skip_standard_library():
    dar = Dar.load(AMULET_DAR)
    names = {view.main.name for view in dar.siblings()}

    assert "splice-util" in names
    assert not any(name.startswith("daml-") for name in names)
    assert dar.main.name not in names
