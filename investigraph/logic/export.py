"""
Finalize the dataset in the lakehouse
"""

from typing import TYPE_CHECKING

from followthemoney import StatementEntity
from followthemoney.proxy import E
from ftm_lakehouse import operation as lake_ops
from ftm_lakehouse import update_dataset
from ftmq.aggregate import merge
from ftmq.model import Dataset
from ftmq.util import make_entity

if TYPE_CHECKING:
    from investigraph.model import DatasetContext


def proxy_merge(self: E, other: E) -> E:
    """
    Used to override `EntityProxy.merge` in `investigraph.__init__.py`
    """
    return merge(
        make_entity(self.to_dict(), StatementEntity),
        make_entity(other.to_dict(), StatementEntity),
        downgrade=True,
    )


def handle(ctx: "DatasetContext") -> Dataset:
    """
    The export stage. It updates the dataset metadata in the lakehouse,
    optimizes the entity store and (re-)builds the dataset exports
    (`entities.ftm.json`, `index.json`, statistics, ...) within the lakehouse.

    Args:
        ctx: The current runtime `DatasetContext`

    Returns:
        The `Dataset` object of the current pipeline.
    """
    update_dataset(ctx.dataset, **ctx.config.model_dump(exclude={"name"}))
    lake_ops.optimize(ctx.dataset)
    lake_ops.make(ctx.dataset)
    return ctx.config.dataset
