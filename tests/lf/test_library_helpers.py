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

import pytest

from damlisk.cli.main import select_detectors
from damlisk.lf.dar import Dar
from damlisk.lf.index import PackageIndex
from damlisk.output.report import scan_dar
from tests.conftest import LIBRARY_DAR


@pytest.fixture(scope="module")
def library_dar() -> Dar:
    return Dar.load(LIBRARY_DAR)


@pytest.mark.parametrize(
    "check,choice,reported",
    [
        ("stale-fetch", "Pay", True),
        ("time-from-argument", "Unlock", False),
        ("time-from-argument", "Early", True),
        ("unchecked-fetch", "Read", False),
    ],
    ids=["stale-in-helper", "clock-in-helper", "no-clock", "check-in-helper"],
)
def test_choice_follows_library_helper(library_dar, check, choice, reported):
    findings = scan_dar(library_dar, select_detectors(check, None), False)
    owners = {finding.owner for finding in findings}

    assert (f"Main:Desk.{choice}" in owners) == reported


@pytest.mark.parametrize(
    "choice,expected",
    [("Open", {"Lib:Account"}), ("Read", set()), ("Reveal", set())],
    ids=["create-in-helper", "fetch-only", "no-ledger-op"],
)
def test_created_templates_follows_library_helper(library_dar, choice, expected):
    index = PackageIndex(library_dar)
    decls = {decl.owner: decl for decl in index.choices()}

    assert index.created_templates(decls[f"Main:Desk.{choice}"].choice.update) == expected


@pytest.mark.parametrize(
    "siblings,owners", [(False, set()), (True, {"Lib:traced"})], ids=["main-only", "siblings"]
)
def test_library_body_needs_siblings(library_dar, siblings, owners):
    findings = scan_dar(library_dar, select_detectors("debug-trace", None), siblings)

    assert {finding.owner for finding in findings} == owners
