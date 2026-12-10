# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import shutil
import typing

from digitalhub.plugins import ExecutableActions, Runtime, State
from digitalhub.utils.logger.logger import get_logger

from digitalhub_runtime_hera.entities.run._base.spec import RunSpecHeraRun
from digitalhub_runtime_hera.utils.configuration import get_dhcore_workflow, get_hera_pipeline, save_workflow_source
from digitalhub_runtime_hera.utils.functions import run_hera_build

if typing.TYPE_CHECKING:
    from digitalhub.plugins import Run

logger = get_logger(__file__)


class RuntimeHera(Runtime[RunSpecHeraRun]):
    """
    RuntimeHera class.
    """

    def __init__(self, project: str) -> None:
        super().__init__(project)
        self.runtime_dir = self._working_dir("runtime_hera")

    def run(self, run: Run[RunSpecHeraRun]) -> dict:
        """
        Run workflow.
        """
        logger.info("Validating task.")
        action = self._validate_task(run)
        if action != ExecutableActions.BUILD.value:
            raise NotImplementedError

        logger.info(f"Starting task {action}.")
        logger.info("Configure execution.")
        workflow = get_dhcore_workflow(run.spec.workflow)
        source = workflow.spec.to_dict().get("source")
        if source is None:
            raise RuntimeError(f"Workflow '{workflow.name}' has no source.")
        workflow_source = save_workflow_source(self.runtime_dir, source)
        pipeline = get_hera_pipeline(workflow.name, workflow_source, source.get("handler"))

        logger.info("Executing workflow.")
        results = self._execute(run_hera_build, pipeline)

        logger.info("Cleanup")
        shutil.rmtree(self.runtime_dir, ignore_errors=True)

        logger.info("Task completed, returning run status.")
        return {"state": State.COMPLETED.value, "results": results}
