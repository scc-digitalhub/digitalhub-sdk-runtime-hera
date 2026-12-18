# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from digitalhub.plugins import WorkflowStep

from digitalhub_runtime_hera.entities.run._base.status import RunStatusHeraRun


def _node(display_name: str, node_type: str = "Pod", **fields) -> dict:
    """Node as Core writes it in the status, from the Argo workflow."""
    return {
        "id": f"workflow-{display_name}",
        "name": f"workflow.{display_name}",
        "display_name": display_name,
        "type": node_type,
        "state": "Running",
        "start_time": "2026-12-18T10:00:00Z",
        "end_time": None,
        "exit_code": None,
        "function": None,
        "action": None,
        **fields,
    }


def test_steps_are_the_pods_by_function_and_action_with_duration_and_exit_code_once_finished() -> None:
    status = RunStatusHeraRun(
        state="RUNNING",
        nodes=[
            _node("workflow-abc12", node_type="DAG"),
            _node(
                "dag-op-download-data-1a2b3c4d",
                function="download-data",
                action="job",
                state="Succeeded",
                end_time="2026-12-18T10:01:02Z",
                exit_code="0",
            ),
            _node(
                "dag-op-process-spire-5e6f7a8b",
                function="process-spire",
                action="job",
                state="Failed",
                end_time="2026-12-18T10:00:30Z",
                exit_code="1",
            ),
            _node(
                "dag-op-process-measures-9c0d1e2f",
                function="process-measures",
                action="job",
                state="Pending",
                start_time=None,
            ),
        ],
    )

    assert status.steps() == {
        "download-data (job)": WorkflowStep("Succeeded", 62.0, "0"),
        "process-spire (job)": WorkflowStep("Failed", 30.0, "1"),
        "process-measures (job)": WorkflowStep("Pending"),
    }


def test_steps_with_the_same_function_and_action_go_by_their_argo_name() -> None:
    status = RunStatusHeraRun(
        nodes=[
            _node("dag-op-train-1a2b3c4d", function="train", action="job"),
            _node("dag-op-train-5e6f7a8b", function="train", action="job"),
            _node("dag-op-train-9c0d1e2f", function="train", action="build"),
        ]
    )

    assert status.steps() == {
        "dag-op-train-1a2b3c4d": WorkflowStep("Running"),
        "dag-op-train-5e6f7a8b": WorkflowStep("Running"),
        "train (build)": WorkflowStep("Running"),
    }


def test_a_step_without_a_function_goes_by_its_argo_name() -> None:
    status = RunStatusHeraRun(nodes=[_node("plain-container")])

    assert status.steps() == {"plain-container": WorkflowStep("Running")}


def test_a_run_without_nodes_has_no_steps() -> None:
    assert RunStatusHeraRun(state="READY").steps() == {}
