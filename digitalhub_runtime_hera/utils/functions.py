# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from inspect import signature
from types import FunctionType

from digitalhub.utils.generic_utils import encode_string


def run_hera_build(pipeline: FunctionType, *args, **kwargs) -> dict:
    """
    Build Hera pipeline as YAML.
    """
    from hera.workflows import Workflow

    if dict(signature(pipeline).parameters):
        raise RuntimeError(f"Function {pipeline.__name__} must not have arguments.")
    workflow = pipeline()
    if not isinstance(workflow, Workflow):
        raise TypeError(f"Expected Hera Workflow, got {type(workflow)}. Your function must return a Hera Workflow.")
    return {"workflow": encode_string(workflow.to_yaml())}
