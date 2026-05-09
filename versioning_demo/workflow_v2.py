"""OrderWorkflow v2 - PINNED versioning, breaking changes from v1."""

import asyncio
from datetime import timedelta

from temporalio import common, workflow

with workflow.unsafe.imports_passed_through():
    from versioning_demo.activities import process_order_v2, validate_order


@workflow.defn(
    name="OrderWorkflow", versioning_behavior=common.VersioningBehavior.PINNED
)
class OrderWorkflowV2:
    """V2 order workflow. Breaking changes from v1."""

    @workflow.run
    async def run(self) -> str:
        workflow.logger.info("OrderWorkflow v2 started")

        duration_ns = 5 * 60 * 1_000_000_000  # 5 minutes
        start_ns = workflow.time_ns()
        iteration = 0

        while workflow.time_ns() - start_ns < duration_ns:
            iteration += 1
            # Breaking change #1: validate before every step (v1 skips validation)
            await workflow.execute_activity(
                validate_order,
                start_to_close_timeout=timedelta(seconds=10),
            )
            # Breaking change #2: different activity entirely
            await workflow.execute_activity(
                process_order_v2,
                workflow.info().workflow_id,
                start_to_close_timeout=timedelta(seconds=10),
            )
            if workflow.time_ns() - start_ns < duration_ns:
                await asyncio.sleep(30)

        workflow.logger.info(
            "OrderWorkflow v2 completed after %d iterations", iteration
        )
        return f"v2 completed: {iteration} iterations"
