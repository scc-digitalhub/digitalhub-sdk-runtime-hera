# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

import pytest
from digitalhub.factory.registry import registry
from digitalhub.utils.exceptions import BuilderError
from plugin_contract import check_plugin_package

from digitalhub_runtime_hera.entities._commons.enums import EntityKinds
from digitalhub_runtime_hera.runtimes.builder import RuntimeHeraBuilder


def test_runtime_honours_the_plugin_contract() -> None:
    check_plugin_package("digitalhub_runtime_hera", kinds=EntityKinds)


@pytest.mark.parametrize(
    "kind", [EntityKinds.WORKFLOW_HERA, EntityKinds.TASK_HERA_PIPELINE, EntityKinds.RUN_HERA_PIPELINE]
)
def test_workflow_and_pipeline_kinds_have_no_runtime_in_the_sdk(kind) -> None:
    with pytest.raises(BuilderError, match="its runs execute only in Core"):
        registry.get_runtime_builder(kind.value)


@pytest.mark.parametrize("kind", [EntityKinds.TASK_HERA_BUILD, EntityKinds.RUN_HERA_BUILD])
def test_build_kinds_have_the_hera_runtime(kind) -> None:
    assert isinstance(registry.get_runtime_builder(kind.value), RuntimeHeraBuilder)
