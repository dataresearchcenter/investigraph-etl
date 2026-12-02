from typing import TYPE_CHECKING, Any, Callable, ClassVar, Literal, TypeAlias

from anystore.util import pydantic_merge
from banal import ensure_list, keys_values
from pydantic import BaseModel
from runpandarun import Playbook

from investigraph.model.mapping import QueryMapping
from investigraph.settings import Settings
from investigraph.util import get_func

if TYPE_CHECKING:
    from investigraph.model.context import DatasetContext, SourceContext

from investigraph.model.source import Source

settings = Settings()

CTX: TypeAlias = "SourceContext | DatasetContext"


class Stage(BaseModel):
    default_handler: ClassVar[str] = ""
    handler: str = ""

    def __init__(self, **data):
        data["handler"] = data.pop("handler", self.default_handler)
        super().__init__(**data)

    def get_handler(self) -> Callable:
        return get_func(self.handler)

    def handle(self, ctx: CTX, *args, **kwargs) -> Any:
        handler = self.get_handler()
        return handler(ctx, *args, **kwargs)


class SeedStage(Stage):
    default_handler = settings.seeder

    uri: str | None = None
    """Base uri for sources"""

    prefix: str | None = None
    """Only include sources with given name prefix"""

    exclude_prefix: str | None = None
    """Exclude sources with given name prefix"""

    glob: str | list[str] | None = None
    """Only include sources that match this glob pattern(s)"""

    storage_options: dict[str, Any] | None = None
    """Pass through kwargs to `fsspec`"""

    source_options: dict[str, Any] | None = None
    """Pass through extra data to source object"""


class ExtractStage(Stage):
    default_handler = settings.extractor

    sources: list[Source] = []
    pandas: Playbook = Playbook()
    incremental_key: Literal["version", "uri"] = "version"
    """Skip sources in incremental runs by their uri and current version (etag or
    content hash, requested from the source), or by their uri alone"""

    def __init__(self, **data):
        super().__init__(**data)
        for source in self.sources:
            if source.pandas is not None:
                source.pandas = pydantic_merge(self.pandas, source.pandas)
            else:
                source.pandas = source.pandas or self.pandas


class TransformStage(Stage):
    default_handler = settings.transformer

    queries: list[QueryMapping] = []

    def __init__(self, **data):
        data["queries"] = ensure_list(keys_values(data, "queries", "query"))
        super().__init__(**data)
