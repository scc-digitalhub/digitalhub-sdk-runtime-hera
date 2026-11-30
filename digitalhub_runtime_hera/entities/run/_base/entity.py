# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import ResultsRunMixin, Run

from digitalhub_runtime_hera.entities.run._base.spec import RunSpecHeraRun
from digitalhub_runtime_hera.entities.run._base.status import RunStatusHeraRun


class RunHeraRun(ResultsRunMixin, Run[RunSpecHeraRun, RunStatusHeraRun]):
    """
    RunHeraRun class.
    """
