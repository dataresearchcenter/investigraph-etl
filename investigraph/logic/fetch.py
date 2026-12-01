"""Fetch remote files (e.g. PDFs), store in archive and get Document entities
back to work with"""

from pathlib import PurePosixPath
from typing import Any, Iterable
from urllib.parse import unquote, urlparse

from anystore.types import SDict
from banal import ensure_dict
from followthemoney import StatementEntity
from ftmq.util import make_entity
from memorious.logic.fetch import create_fetch_client
from memorious.operations.store import store_lakehouse_file
from rigour.mime import normalize_mimetype


def fetch_file(
    dataset: str,
    url: str,
    cache_key: str | None = None,
    fetch_options: SDict | None = None,
    mimetypes: Iterable[str] | None = None,
    **extra_data: Any,
) -> list[StatementEntity]:
    """
    Retrieve a remote file via http. Uses `memorious.logic.fetch` module for
    internal caching. Stores the bytes content in the configured
    `LAKEHOUSE_URI` for the given dataset, with its metadata as json next to
    the blob (same as the `memorious.operations.store.lakehouse` operation).
    If `cache_key` was fetched before, nothing is fetched and the entities of
    that fetch are returned.

    Args:
        dataset: Investigraph dataset
        url: Remote url to fetch
        cache_key: Cache key to use for incremental skipping
        fetch_options: Pass through kwargs to `memorious.logic.fetch.fetch`
        mimetypes: Accepted mime types. Any other (e.g. an error page served
            with status 200) raises a `ValueError` before metadata, entities
            and cache are written, so the next run fetches it again (as it
            does for a cached file of another type).
        extra_data: Extra metadata to store next to the file. `key` (its path,
            default: the url path), `name` and `mimetype` describe the file,
            `id` is the id of its entity and FtM properties (e.g. `title`) are
            added to it.

    Returns:
        The `Folder` entities of the file's path, then its entity
    """
    accepted = {normalize_mimetype(m) for m in mimetypes or ()}
    with create_fetch_client(dataset=dataset) as client:
        tag = client.context.make_key(f"fetch_file_entities/{cache_key}")
        if cache_key and client.context.check_incremental(cache_key):
            cached = client.context.tags.get(tag)
            if cached is not None:
                found = [make_entity(e, StatementEntity, dataset) for e in cached]
                if not accepted or found[-1].first("mimeType") in accepted:
                    return found
        res = client.get(url, **ensure_dict(fetch_options))
        assert res is not None
        if accepted and res.content_type not in accepted:
            raise ValueError(f"Unexpected mime type `{res.content_type}`: `{url}`")
        key = extra_data.get("key") or unquote(urlparse(url).path).strip("/")
        # here `name` is the file name, not the entity's
        name = extra_data.pop("name", None) or res.file_name or PurePosixPath(key).name
        entities: list[StatementEntity] = store_lakehouse_file(
            client.context.archive,
            {**res.serialize(), "sourceUrl": url, **extra_data},
            key,
            name,
            extra_data.get("mimetype") or res.content_type,
            cache_key or res.request_id,
        )
        if cache_key:
            client.context.mark_incremental(cache_key)
            client.context.tags.put(tag, [e.to_dict() for e in entities])
        return entities
