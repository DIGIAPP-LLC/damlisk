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

from dazl.damlast import daml_lf_1 as lf

from damlisk.detectors.abstract_detector import AbstractDetector
from damlisk.detectors.contracts.stale_fetch import StaleScan
from damlisk.lf.flow import peel
from damlisk.lf.index import PackageIndex
from damlisk.lf.tree import all_terms, find_all
from damlisk.output.finding import Confidence, Finding, Impact

DEPTH = 3


def updated(upd: lf.Expr.RecUpd) -> list[str]:
    """Return the fields set by the record updates nested inside `upd`, innermost last."""
    fields = []
    inner = upd.record.rec_upd
    while inner is not None:
        fields.append(inner.field)
        inner = inner.record.rec_upd
    return fields


def twice(root: lf.Expr) -> list[str]:
    """Return each field that a chain of record updates in `root` sets more than once."""
    found: list[str] = []
    upds = find_all(root, lf.Expr.RecUpd)
    for upd in upds:
        field = upd.node.field
        if field in updated(upd.node) and field not in found:
            found.append(field)
    return found


class WriteScan:
    def __init__(self, index: PackageIndex) -> None:
        """Reuse the helper resolution of the stale-fetch scan."""
        self.scan = StaleScan(index)

    def creates(self, expr: lf.Expr, depth: int = 0) -> bool:
        """Return True if `expr` creates a contract, also through damlc helpers."""
        if expr.update is not None:
            return expr.update.create is not None
        call = expr.app
        if call is None or depth >= DEPTH:
            return False
        helper = self.scan.flow.helper(call.fun, frozenset())
        if helper is None:
            return False
        return self.creates(peel(helper.body), depth + 1)

    def archived(self, expr: lf.Expr, depth: int = 0) -> lf.Expr | None:
        """Return the contract id `expr` archives, following helpers that pass it on."""
        action = self.scan.action(expr)
        if action is not None:
            ex = action.update.exercise
            return action.cid if ex is not None and ex.choice == "Archive" else None
        call = expr.app
        if call is None or depth >= DEPTH:
            return None
        helper = self.scan.flow.helper(call.fun, frozenset())
        if helper is None:
            return None
        cid = self.archived(peel(helper.body), depth + 1)
        if cid is None:
            return None
        params = helper.params(len(call.args))
        if cid.var in params:
            return call.args[params.index(cid.var)]
        return cid

    def dropped(self, block: lf.Block) -> list[str]:
        """Return each binder of `block` that is created and archived by the next statement."""
        found = []
        steps = [binding.bound for binding in block.bindings] + [block.body]
        for pos, binding in enumerate(block.bindings):
            if not self.creates(binding.bound):
                continue
            cid = self.archived(steps[pos + 1])
            if cid is not None and cid.var == binding.binder.var:
                found.append(binding.binder.var)
        return found


class WriteAfterWrite(AbstractDetector):
    ARGUMENT = "write-after-write"
    HELP = "Field set twice in one record update, or contract archived right after create"
    IMPACT = Impact.INFORMATIONAL
    CONFIDENCE = Confidence.HIGH
    WIKI_TITLE = "Write after write"
    WIKI_DESCRIPTION = (
        "A record update sets the same field twice (`this with amount = a, amount = b`), so "
        "the first value is silently dropped, or a `create` is followed straight away by an "
        "`Archive` of the contract it returned, so the create has no effect."
    )
    WIKI_EXPLOIT_SCENARIO = (
        "`create this with amount = newAmount, amount = amount`: a copy-paste slip keeps the "
        "old balance, and the update the choice was written for never happens."
    )
    WIKI_RECOMMENDATION = (
        "Set each field once. Remove a create whose contract is archived at once, or archive "
        "the contract that was meant to go."
    )

    def _detect(self) -> list[Finding]:
        """Report each body with a field set twice or a contract archived right after create."""
        scan = WriteScan(self.index)
        findings = []
        bodies = self.index.bodies()
        for body in bodies:
            issues = [f"`{field}` is set twice in one record update" for field in twice(body.expr)]
            terms = all_terms(body.expr, body.loc)
            for term in terms:
                node = term.node
                if isinstance(node, lf.Update) and node.block is not None:
                    names = scan.dropped(node.block)
                    issues.extend(
                        f"`{name}` is archived right after it is created" for name in names
                    )
            if issues:
                message = f"{body.owner}: {'; '.join(issues)}"
                findings.append(self.finding(body.owner, message, body.loc))
        return findings
