# SPDX-FileCopyrightText: © 2025 DSLab - Fondazione Bruno Kessler
#
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from datetime import datetime

from digitalhub.plugins import RunStatusWorkflow, WorkflowStep


def _seconds(node: dict) -> float | None:
    """Seconds from the start to the end of a finished node, None while it runs; Z is replaced for Python 3.10."""
    if node.get("start_time") is None or node.get("end_time") is None:
        return None
    start, end = (datetime.fromisoformat(node[key].replace("Z", "+00:00")) for key in ("start_time", "end_time"))
    return (end - start).total_seconds()


class RunStatusHeraRun(RunStatusWorkflow):
    """
    RunStatusHeraRun status.
    """

    outputs: dict | None = None
    results: dict | None = None
    nodes: list[dict] | None = None

    def steps(self) -> dict[str, WorkflowStep]:
        """Pods of the workflow by function and action, or by Argo name when these are missing or shared."""
        pods = [node for node in self.nodes or [] if node["type"] == "Pod"]
        labels = [
            f"{node['function']} ({node.get('action')})" if node.get("function") else node["display_name"]
            for node in pods
        ]
        return {
            label if labels.count(label) == 1 else node["display_name"]: WorkflowStep(
                node["state"], _seconds(node), node.get("exit_code")
            )
            for node, label in zip(pods, labels)
        }
