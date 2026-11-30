# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from digitalhub.plugins import ExecutableBuildMixin, SourceEntityMixin, Workflow
from digitalhub.utils.file_utils import eval_py_type

from digitalhub_runtime_hera.entities.workflow.hera.spec import WorkflowSpecHera


class WorkflowHera(SourceEntityMixin, ExecutableBuildMixin, Workflow[WorkflowSpecHera]):
    """
    WorkflowHera class.
    """

    def _is_inlineable_source(self, path: str) -> bool:
        return eval_py_type(path)
