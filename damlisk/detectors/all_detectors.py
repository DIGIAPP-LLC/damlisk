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

from damlisk.detectors.abstract_detector import AbstractDetector
from damlisk.detectors.assets.arbitrary_party import ArbitraryParty
from damlisk.detectors.assets.stuck_asset import StuckAsset
from damlisk.detectors.authorization.controller_arg import ControllerFromArgument
from damlisk.detectors.authorization.delegated_leak import DelegatedLeak
from damlisk.detectors.authorization.hardcoded_party import HardcodedParty
from damlisk.detectors.authorization.over_disclosure import OverDisclosure
from damlisk.detectors.authorization.unprotected_archive import UnprotectedArchive
from damlisk.detectors.contracts.stale_fetch import StaleFetch
from damlisk.detectors.contracts.unsafe_primitive import UnsafePrimitive
from damlisk.detectors.contracts.untrusted_interface import UntrustedInterface
from damlisk.detectors.hygiene.aborting_choice import AbortingChoice
from damlisk.detectors.hygiene.boolean_cst import BooleanConstant
from damlisk.detectors.hygiene.boolean_equal import BooleanEqual
from damlisk.detectors.hygiene.debug_trace import DebugTrace
from damlisk.detectors.hygiene.discarded_update import DiscardedUpdate
from damlisk.detectors.hygiene.rtlo import Rtlo
from damlisk.detectors.hygiene.tautological_compare import TautologicalCompare
from damlisk.detectors.hygiene.unused_field import UnusedTemplateField
from damlisk.detectors.hygiene.write_after_write import WriteAfterWrite
from damlisk.detectors.loops.ledger_op_in_loop import LedgerOpInLoop
from damlisk.detectors.loops.unbounded_input_loop import UnboundedInputLoop
from damlisk.detectors.time.time_dependence import TimeDependence
from damlisk.detectors.time.weak_randomness import WeakRandomness
from damlisk.detectors.upgrade.sdk_version import SdkVersion
from damlisk.detectors.validation.amount_tolerance import AmountTolerance
from damlisk.detectors.validation.divide_multiply import DivideBeforeMultiply
from damlisk.detectors.validation.hash_concat import HashConcatCollision
from damlisk.detectors.validation.ignored_optional import IgnoredOptional
from damlisk.detectors.validation.missing_amount import MissingAmountCheck
from damlisk.detectors.validation.missing_ensure import MissingEnsure
from damlisk.detectors.validation.nonconsuming_create import NonconsumingCreate
from damlisk.detectors.validation.partial_function import PartialFunction
from damlisk.detectors.validation.time_argument import TimeFromArgument
from damlisk.detectors.validation.time_equality import TimeEquality
from damlisk.detectors.validation.unchecked_fetch import UncheckedFetch
from damlisk.detectors.validation.unconsumed_input import UnconsumedInput

DETECTORS: tuple[type[AbstractDetector], ...] = (
    BooleanConstant,
    BooleanEqual,
    ControllerFromArgument,
    MissingAmountCheck,
    UnusedTemplateField,
    HardcodedParty,
    PartialFunction,
    DiscardedUpdate,
    NonconsumingCreate,
    UncheckedFetch,
    TimeFromArgument,
    AmountTolerance,
    DivideBeforeMultiply,
    UnconsumedInput,
    AbortingChoice,
    HashConcatCollision,
    TimeEquality,
    TautologicalCompare,
    UnprotectedArchive,
    MissingEnsure,
    OverDisclosure,
    UnsafePrimitive,
    DebugTrace,
    StuckAsset,
    SdkVersion,
    Rtlo,
    DelegatedLeak,
    UntrustedInterface,
    ArbitraryParty,
    TimeDependence,
    WeakRandomness,
    LedgerOpInLoop,
    UnboundedInputLoop,
    StaleFetch,
    IgnoredOptional,
    WriteAfterWrite,
)
