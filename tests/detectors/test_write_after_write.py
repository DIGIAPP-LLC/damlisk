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
from dazl.damlast import daml_lf_1 as lf

from damlisk.detectors.hygiene.write_after_write import WriteAfterWrite, WriteScan, twice, updated
from damlisk.lf.dar import Dar
from damlisk.lf.index import PackageIndex
from damlisk.lf.tree import all_terms
from tests.conftest import SPLICE_DARS

REF = lf.ModuleRef(lf.PackageRef("pkg"), lf.DottedName(("Main",)))
TYCON = lf.Type.Con(lf.TypeConName(REF, ("Account",)), ())


def upd(record, field):
    value = lf.Expr(var="v")
    return lf.Expr(rec_upd=lf.Expr.RecUpd(TYCON, field, record, value))


THIS = lf.Expr(var="this")


@pytest.mark.parametrize(
    "expr,expected",
    [
        (upd(THIS, "amount"), []),
        (upd(upd(THIS, "amount"), "owner"), ["amount"]),
        (upd(upd(upd(THIS, "a"), "b"), "c"), ["b", "a"]),
    ],
    ids=["single", "two", "three"],
)
def test_updated(expr, expected):
    assert updated(expr.rec_upd) == expected


@pytest.mark.parametrize(
    "expr,expected",
    [
        (upd(upd(THIS, "amount"), "amount"), ["amount"]),
        (upd(upd(upd(THIS, "amount"), "owner"), "amount"), ["amount"]),
        (upd(upd(THIS, "amount"), "owner"), []),
        (upd(upd(upd(THIS, "a"), "a"), "a"), ["a"]),
    ],
    ids=["same", "gap", "different", "three-times"],
)
def test_twice(expr, expected):
    assert twice(expr) == expected


def dropped_of(index, choice):
    scan = WriteScan(index)
    found = []
    bodies = [b for b in index.bodies() if b.owner == f"Main:Account.{choice}.update"]
    for body in bodies:
        terms = all_terms(body.expr)
        for term in terms:
            node = term.node
            if isinstance(node, lf.Update) and node.block is not None:
                found.extend(scan.dropped(node.block))
    return found


@pytest.mark.parametrize(
    "choice,expected",
    [
        ("Touch", ["cid"]),
        ("TouchHelper", ["cid"]),
        ("Spawn", []),
        ("SpawnAndUse", []),
        ("ArchiveOther", []),
    ],
    ids=["archive", "exercise-archive", "kept", "used", "other-cid"],
)
def test_dropped(waw_index, choice, expected):
    assert dropped_of(waw_index, choice) == expected


def test_detector_reports_example_violations(waw_index):
    found = WriteAfterWrite(waw_index).detect()
    rows = [(f.owner, f.line) for f in found]

    assert rows == [
        ("Main:Account.SetNested.update", 18),
        ("Main:Account.SetTwice.update", 11),
        ("Main:Account.Touch.update", 32),
        ("Main:Account.TouchHelper.update", 38),
    ]


@pytest.mark.parametrize("dar_path", SPLICE_DARS, ids=[p.stem for p in SPLICE_DARS])
def test_detector_is_silent_on_splice(dar_path):
    assert WriteAfterWrite(PackageIndex(Dar.load(dar_path))).detect() == []
