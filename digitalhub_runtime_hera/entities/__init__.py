# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import (
    Action,
    ExecFamily,
    ExecutableActions,
    RunDef,
    SourceBuilderMixin,
    TaskDef,
    TaskSpecWorkflow,
    WorkflowDef,
)

from digitalhub_runtime_hera.entities._commons.enums import Actions, EntityKinds
from digitalhub_runtime_hera.entities.run._base.entity import RunHeraRun
from digitalhub_runtime_hera.entities.run._base.spec import RunSpecHeraRun
from digitalhub_runtime_hera.entities.run._base.status import RunStatusHeraRun
from digitalhub_runtime_hera.entities.workflow.hera.entity import WorkflowHera
from digitalhub_runtime_hera.entities.workflow.hera.spec import WorkflowSpecHera

# Imported on first use: the entities register even when the runtime cannot be
# imported, and the import error is reported when a run executes locally.
RUNTIME_HERA_BUILDER = "digitalhub_runtime_hera.runtimes.builder:RuntimeHeraBuilder"

hera = ExecFamily(
    executable=WorkflowDef(
        EntityKinds.WORKFLOW_HERA, WorkflowSpecHera, entity=WorkflowHera, mixins=(SourceBuilderMixin,)
    ),
    actions={
        Actions.PIPELINE: Action(
            task=TaskDef(EntityKinds.TASK_HERA_PIPELINE, TaskSpecWorkflow),
            run=RunDef(EntityKinds.RUN_HERA_PIPELINE, RunSpecHeraRun, entity=RunHeraRun, status=RunStatusHeraRun),
        ),
        ExecutableActions.BUILD: Action(
            task=TaskDef(EntityKinds.TASK_HERA_BUILD, TaskSpecWorkflow),
            run=RunDef(EntityKinds.RUN_HERA_BUILD, RunSpecHeraRun, entity=RunHeraRun, status=RunStatusHeraRun),
            runtime_builder=RUNTIME_HERA_BUILDER,
        ),
    },
)

entity_plugins = (*hera.plugins(),)
