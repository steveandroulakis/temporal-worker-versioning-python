"""Worker v1 - build_id='1.0', registers OrderWorkflowV1 + process_order."""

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

from versioning_demo.activities import process_order
from versioning_demo.workflow_v1 import OrderWorkflowV1

TASK_QUEUE = "versioning-demo"
DEPLOYMENT_NAME = "order-processing"

logging.basicConfig(
    level=logging.INFO,
    handlers=[RichHandler(rich_tracebacks=True, markup=True)],
)


async def main() -> None:
    """Run worker v1."""
    client = await Client.connect("localhost:7233")

    restrictions = SandboxRestrictions.default.with_passthrough_modules(
        "rich",
    )

    worker = Worker(
        client,
        task_queue=TASK_QUEUE,
        workflows=[OrderWorkflowV1],
        activities=[process_order],
        deployment_config=WorkerDeploymentConfig(
            version=WorkerDeploymentVersion(
                deployment_name=DEPLOYMENT_NAME, build_id="1.0"
            ),
            use_worker_versioning=True,
        ),
        workflow_runner=SandboxedWorkflowRunner(restrictions=restrictions),
    )

    logging.info("Worker [bold yellow]v1.0[/] started, polling on %s", TASK_QUEUE)
    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
