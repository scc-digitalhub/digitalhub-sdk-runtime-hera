# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from digitalhub.plugins import ConfigurationVars

pytest.importorskip("hera")

import digitalhub_runtime_hera.dsl as dsl_module


def _labels(monkeypatch, function_name: str, template: dict) -> dict:
    """Labels of the container template of a step that runs ``function_name``."""
    monkeypatch.setenv(ConfigurationVars.DHCORE_WORKFLOW_IMAGE.value, "workflow-image")
    function = SimpleNamespace(
        key=f"store://project/function/python/{function_name}:function-id",
        name=function_name,
        id="function-id",
    )
    monkeypatch.setattr(dsl_module, "get_function", Mock(return_value=function))
    return dsl_module.container_template(template=template, function=function_name).labels


def test_the_template_of_a_step_gives_core_its_function_and_action(monkeypatch) -> None:
    labels = _labels(monkeypatch, "train-model", {"action": "job"})

    assert labels == {
        "hera-digitalhub-runtime-function": "train-model",
        "hera-digitalhub-runtime-function_id": "function-id",
        "hera-digitalhub-runtime-action": "job",
    }


@pytest.mark.parametrize("function_name", ["model+v2", "a" * 64])
def test_a_function_name_that_is_not_a_label_value_is_left_out(monkeypatch, function_name) -> None:
    labels = _labels(monkeypatch, function_name, {"action": "job"})

    assert labels == {
        "hera-digitalhub-runtime-function_id": "function-id",
        "hera-digitalhub-runtime-action": "job",
    }
