# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import shutil
import typing
from collections.abc import Callable

from digitalhub.plugins import ExecutableActions, Runtime
from digitalhub.utils.logger.logger import get_logger

from digitalhub_runtime_hera.entities.run._base.spec import RunSpecHeraRun
from digitalhub_runtime_hera.utils.configuration import get_dhcore_workflow, get_hera_pipeline, save_workflow_source
from digitalhub_runtime_hera.utils.functions import run_hera_build
from digitalhub_runtime_hera.utils.outputs import build_status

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
        executable: Callable = self._get_executable(action)

        logger.info(f"Starting task {action}.")
        spec = run.spec

        logger.info("Collecting inputs.")
        workflow_args = self._collect_inputs(spec)

        logger.info("Configure execution.")
        hera_workflow: Callable = self._configure_execution(spec)

        logger.info("Executing workflow.")
        results = self._execute(executable, hera_workflow, workflow_args)

        logger.info("Collecting outputs.")
        status = build_status(results)

        logger.info("Cleanup")
        self._cleanup()

        logger.info("Task completed, returning run status.")
        return status

    @staticmethod
    def _get_executable(action: str) -> Callable:
        """
        Select workflow according to action.
        """
        if action == ExecutableActions.BUILD.value:
            return run_hera_build
        raise NotImplementedError

    ##############################
    # Helpers
    ##############################
    def _collect_inputs(self, spec: RunSpecHeraRun) -> dict:
        """
        Collect inputs.
        """
        logger.info("Getting parameters.")
        return spec.parameters or {}

    ##############################
    # Configuration
    ##############################

    def _configure_execution(self, spec: RunSpecHeraRun) -> Callable:
        """
        Create Hera pipeline and prepare parameters.
        """
        # Setup function source and specs
        logger.info("Getting workflow source, specs and pipeline.")
        dhcore_workflow = get_dhcore_workflow(spec.workflow)
        source = dhcore_workflow.spec.to_dict().get("source")
        if source is None:
            raise RuntimeError(f"Workflow '{dhcore_workflow.name}' has no source.")
        workflow_source = save_workflow_source(self.runtime_dir, source)
        return get_hera_pipeline(dhcore_workflow.name, workflow_source, source.get("handler"))

    ##############################
    # Cleanup
    ##############################

    def _cleanup(self) -> None:
        """
        Cleanup root folder.
        """
        shutil.rmtree(self.runtime_dir, ignore_errors=True)
