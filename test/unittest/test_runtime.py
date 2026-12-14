# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import digitalhub.stores.session as session_module
import pytest
from digitalhub.stores.session import Session
from digitalhub.utils.generic_utils import encode_string

import digitalhub_runtime_hera.runtimes.runtime as runtime_module
from digitalhub_runtime_hera.runtimes.runtime import RuntimeHera


@pytest.fixture
def project_root(monkeypatch, tmp_path) -> Path:
    """Give the project a local root in ``tmp_path``, without Core, and a workflow that returns its source path."""
    root = tmp_path / "root"
    root.mkdir()
    session = Session(transport=Mock(), identity=Mock())
    session.project("project").remember({}, str(root))
    monkeypatch.setattr(session_module, "_session", session)
    monkeypatch.setattr(RuntimeHera, "_validate_task", Mock(return_value="build"))
    source = {"base64": encode_string("def pipeline():\n    return __file__\n"), "handler": "pipeline"}
    workflow = SimpleNamespace(name="workflow", spec=SimpleNamespace(to_dict=lambda: {"source": source}))
    monkeypatch.setattr(runtime_module, "get_dhcore_workflow", Mock(return_value=workflow))
    return root


def _run() -> SimpleNamespace:
    return SimpleNamespace(spec=SimpleNamespace(workflow="hera://project/workflow:id"))


def test_a_build_saves_the_workflow_outside_the_project_root_and_removes_it(monkeypatch, project_root) -> None:
    monkeypatch.setattr(runtime_module, "run_hera_build", lambda pipeline: pipeline())

    status = RuntimeHera("project").run(_run())

    source = Path(status["results"])
    assert not source.is_relative_to(project_root)
    assert not source.parent.exists()


def test_a_failing_build_removes_the_workflow_source(monkeypatch, project_root) -> None:
    sources = []

    def fail(pipeline) -> None:
        sources.append(Path(pipeline()))
        raise ValueError("argo down")

    monkeypatch.setattr(runtime_module, "run_hera_build", fail)

    with pytest.raises(RuntimeError, match="argo down"):
        RuntimeHera("project").run(_run())

    assert not sources[0].is_relative_to(project_root)
    assert not sources[0].parent.exists()
