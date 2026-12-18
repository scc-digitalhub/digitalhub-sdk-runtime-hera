# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import json
import os
import re
from uuid import uuid4

import slugify
from digitalhub import get_function
from digitalhub.plugins import ConfigurationVars, RuntimeEnvVar
from hera.workflows import DAG, Artifact, Container, Parameter, Step, Steps, Task
from hera.workflows import models as m
from hera.workflows._context import _context

# Core names the steps in the run status from these labels of their templates.
LABEL_PREFIX = "hera-digitalhub-runtime-"
# Kubernetes label values: at most 63 characters, alphanumeric at both ends.
LABEL_VALUE = re.compile(r"[A-Za-z0-9]([-A-Za-z0-9_.]{0,61}[A-Za-z0-9])?")


def step(**step_kwargs) -> Task | Step:
    """
    Create a step from a container template and function name.

    Parameters
    ----------
    **step_kwargs : dict
        Keyword arguments for ``container_template``: template, function,
        function_id, name, inputs and outputs.

    Returns
    -------
    Task | Step
        A Hera task inside a DAG, or a step inside Steps, configured with
        the specified container template and parameters.

    Raises
    ------
    TypeError
        If called outside of a DAG or Steps context.
    """
    inner_ctx = _context.pieces[-1]
    if isinstance(inner_ctx, DAG):
        op_type = "dag-op-"
    elif isinstance(inner_ctx, Steps):
        op_type = "step-op-"
    else:
        raise TypeError("step() can only be called inside a DAG or Steps")
    _context.pieces = _context.pieces[:-1]

    inputs = step_kwargs.pop("inputs", None)
    if inputs is not None:
        step_kwargs["inputs"] = list(inputs)
    container = container_template(**step_kwargs)

    _context.pieces.append(inner_ctx)

    name = op_type
    if (kwarg_name := step_kwargs.get("name")) is not None:
        name += kwarg_name + "-"
    elif (func := step_kwargs.get("function")) is not None:
        name += func + "-"
    name += uuid4().hex[:8]
    name = slugify.slugify(name, lowercase=True, separator="-")[:63]

    if isinstance(inner_ctx, DAG):
        return Task(name=name, template=container, arguments=inputs)
    return Step(name=name, template=container, arguments=inputs)


def _labels(function: str, function_id: str, action: str | None) -> dict[str, str]:
    """Labels of the template of a step, without values Kubernetes does not accept as label values."""
    labels = {"function": function, "function_id": function_id, "action": action}
    return {
        LABEL_PREFIX + key: value for key, value in labels.items() if value is not None and LABEL_VALUE.fullmatch(value)
    }


def container_template(
    template: dict,
    function: str,
    function_id: str | None = None,
    name: str | None = None,
    inputs: list | None = None,
    outputs: list | None = None,
    **kwargs,
) -> Container:
    """
    Create a Hera container template for workflow execution.

    The template carries the labels Core reads to name the step in the
    run status: function name and id, and action.

    Parameters
    ----------
    template : dict
        Parameters template to pass to function.run().
    function : str
        Function name to execute.
    function_id : str
        Unique identifier for the function.
    name : str
        Custom name for the step.
    inputs : list
        List of input parameter names for the step.
    outputs : list
        List of output parameter names for the step.

    Returns
    -------
    Container
        A Hera container template configured with the specified entity,
        inputs, outputs, and execution parameters.

    Raises
    ------
    RuntimeError
        If the function is not found, or if the workflow image environment
        variable is not set.
    """

    cmd = ["python"]
    args = ["step.py"]

    try:
        project = os.environ.get(RuntimeEnvVar.PROJECT.value)
        exec_entity = get_function(function, project=project, entity_id=function_id)
    except Exception as e:
        raise RuntimeError("Function or workflow not found.") from e
    args.extend(["--entity", str(exec_entity.key)])
    args.extend(["--kwargs", json.dumps(template, cls=PipelineParamEncoder)])

    image = os.environ.get(ConfigurationVars.DHCORE_WORKFLOW_IMAGE.value)
    if image is None:
        raise RuntimeError(f"Env var '{ConfigurationVars.DHCORE_WORKFLOW_IMAGE.value}' is not set")

    outputs = outputs if outputs is not None else []
    step_outputs = []
    for o in outputs:
        path = "/tmp/entity_" + str(o).replace(".", "_").replace("/", "_")
        step_outputs.append(Artifact(name=o, path=path))
        step_outputs.append(Parameter(name=o, value_from=m.ValueFrom(path=path), output=True))

    inputs = inputs if inputs is not None else []
    step_inputs = [Parameter(name=i) for i in inputs]

    cont_name = "container-"
    if name is not None:
        cont_name += name + "-"
    cont_name += exec_entity.name + "-" + str(uuid4().hex[:8])
    cont_name = slugify.slugify(cont_name, lowercase=True, separator="-")[:63]

    return Container(
        name=cont_name,
        image=image,
        command=cmd,
        args=args,
        outputs=step_outputs,
        inputs=step_inputs,
        labels=_labels(exec_entity.name, exec_entity.id, template.get("action")),
    )


class PipelineParamEncoder(json.JSONEncoder):
    """JSON encoder that encodes a hera ``Parameter`` as its value."""

    def default(self, o):
        if isinstance(o, Parameter):
            return o.value
        return super().default(o)
