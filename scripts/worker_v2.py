"""Worker v2 - build_id='2.0', registers OrderWorkflowV2 + v2 activities."""

import asyncio
import logging

from rich.logging import RichHandler
from temporalio.client import Client
from temporalio.common import WorkerDeploymentVersion
from temporalio.worker import Worker, WorkerDeploymentConfig
from temporalio.worker.workflow_sandbox import (
    SandboxedWorkflowRunner,
    SandboxRestrictions,
)

from versioning_demo.activities import process_order_v2, validate_order
from versioning_demo.workflow_v2 import OrderWorkflowV2

TASK_QUEUE = "versioning-demo"
DEPLOYMENT_NAME = "order-processing"

logging.basicConfig(
    level=logging.INFO,
    handlers=[RichHandler(rich_tracebacks=True, markup=True)],
)


async def main() -> None:
    """Run worker v2."""
    client = await Client.connect("localhost:7233")

    restrictions = SandboxRestrictions.default.with_passthrough_modules(
        "rich",
    )

    worker = Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=[OrderWorkflowV2],
        activities=[validate_order, process_order_v2],
        deployment_config=WorkerDeploymentConfig(
            version=WorkerDeploymentVersion(
                deployment_name=DEPLOYMENT_NAME, build_id="2.0"
            ),
            use_worker_versioning=True,
        ),
        workflow_runner=SandboxedWorkflowRunner(restrictions=restrictions),
    )

    logging.info("Worker [bold red]v2.0[/] started, polling on %s", TASK_QUEUE)
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
