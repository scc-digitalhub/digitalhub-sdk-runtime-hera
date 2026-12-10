# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub_runtime_hera.utils import configuration

GIT_SOURCE = "git+https://example.com/group/repo.git"


def test_a_handler_with_module_is_looked_up_in_its_module(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(configuration, "fetch_source", lambda path, source: None)

    path = configuration.save_workflow_source(tmp_path, {"source": GIT_SOURCE, "handler": "pkg.mod:pipeline"})

    assert path == tmp_path / "pkg" / "mod.py"


def test_a_handler_without_module_is_looked_up_in_main_py(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(configuration, "fetch_source", lambda path, source: None)

    path = configuration.save_workflow_source(tmp_path, {"source": GIT_SOURCE, "handler": "pipeline"})

    assert path == tmp_path / "main.py"
