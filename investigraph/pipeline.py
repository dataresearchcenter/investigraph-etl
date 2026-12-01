"""
The main entrypoint for running a dataset config
"""

from contextlib import ExitStack
from datetime import datetime

from anystore.types import Uri
from pydantic import BaseModel

from investigraph.model.config import Config, get_config
from investigraph.model.context import DatasetContext, SourceContext


class WorkflowRun(BaseModel):
    """
    Defines a workflow run
    """

    config: Config
    start: datetime
    end: datetime


def run(config_uri: Uri, export: bool = True) -> WorkflowRun:
    """
    Run the full pipeline (seed, extract, transform, load and export) for the
    given dataset config.

    Args:
        config_uri: Local or remote uri to the dataset config
        export: Finalize the dataset in the lakehouse after loading (this
            rebuilds the dataset exports, which can be expensive for huge
            datasets)
    """
    start = datetime.now()
    config = get_config(config_uri)
    ctx = DatasetContext(config=config)

    # sources are tagged for incremental runs (with the time their processing
    # started) on a clean exit only, after their entities are persisted
    with ExitStack() as incremental:
        sources: list[SourceContext] = []
        for sctx in ctx.get_sources():
            incremental.enter_context(sctx.touch())
            records = sctx.extract()
            proxies = sctx.transform(records)
            sctx.load(proxies)
            sources.append(sctx)

        if not sources:
            ctx.log.info("No data exported as all sources are cached.")
        elif export:
            ctx.export()  # flushes the journal and rebuilds the exports
        else:
            ctx.log.info("Skipping export.")
            ctx.store.flush()

    end = datetime.now()
    return WorkflowRun(start=start, end=end, config=config)
