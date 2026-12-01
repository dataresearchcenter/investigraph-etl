import json
from datetime import date

import pytest
from banal import hash_data
from ftm_lakehouse import get_archive, get_entities
from ftm_lakehouse.helpers.file import make_file_id
from memorious.operations.store import META_PREFIX

from investigraph import pipeline
from investigraph.logic import fetch
from investigraph.model.config import get_config

URL = "http://localhost:8000/all-authorities.csv"


def test_lakehouse_pipeline(lakehouse, fixtures_path):
    uri = fixtures_path / "gdho" / "config.local.yml"
    config = get_config(uri)
    pipeline.run(uri)

    entities = list(get_entities(config.dataset.name).query())
    assert len(entities) > 0
    assert (lakehouse / config.dataset.name / "entities.ftm.json").exists()


def test_fetch_file(lakehouse, fixtures_path):
    (entity,) = fetch.fetch_file("test_fetch", URL)
    checksum = entity.first("contentHash")
    assert get_archive("test_fetch").exists(checksum)
    assert entity.id == make_file_id("all-authorities.csv", checksum)
    assert entity.schema.name == "Table"
    assert entity.first("fileName") == "all-authorities.csv"
    assert entity.first("mimeType") == "text/csv"
    size = (fixtures_path / "all-authorities.csv").stat().st_size
    assert entity.first("fileSize") == str(size)
    assert [e.id for e in fetch.fetch_file("test_fetch", URL)] == [entity.id]


def test_fetch_file_entity(lakehouse):
    """The caller's id, path, file description and FtM properties, as in the
    `lakehouse` operation of memorious"""
    *folders, entity = fetch.fetch_file(
        "test_fetch",
        URL,
        id="my-document",
        key="Sources/Authorities/list.txt",
        name="list.txt",
        mimetype="text/plain",
        title="Authorities",
    )
    assert [f.first("fileName") for f in folders] == ["Sources", "Authorities"]
    assert entity.id == "my-document"
    assert entity.first("parent") == folders[-1].id
    assert entity.schema.name == "PlainText"
    assert entity.first("mimeType") == "text/plain"
    assert entity.first("fileName") == "list.txt"
    assert entity.first("title") == "Authorities"
    assert not entity.has("name")


def test_fetch_file_incremental(lakehouse, monkeypatch):
    *folders, entity = fetch.fetch_file(
        "test_fetch", URL, cache_key="key", key="a/b.csv", title="A"
    )

    def fail(*args):
        raise AssertionError("Should be skipped")

    with monkeypatch.context() as patch:
        patch.setattr(fetch, "store_lakehouse_file", fail)
        # the entities of the first fetch
        *cached_folders, cached = fetch.fetch_file(
            "test_fetch", URL, cache_key="key", title="B"
        )
        assert [f.id for f in cached_folders] == [f.id for f in folders]
        assert cached.id == entity.id
        assert cached.schema == entity.schema
        assert cached.properties == entity.properties
        assert cached.get("title") == ["A"]


def test_fetch_file_mimetypes(lakehouse):
    """Another mime type raises and leaves nothing cached, a cached file of
    another type is fetched again."""
    with pytest.raises(ValueError, match="text/csv"):
        fetch.fetch_file(
            "test_fetch", URL, cache_key="key", mimetypes=["application/pdf"]
        )
    (entity,) = fetch.fetch_file(
        "test_fetch", URL, cache_key="key", mimetypes=["text/csv"]
    )
    assert entity.first("mimeType") == "text/csv"

    # cached without a guard, the guard fetches it again
    fetch.fetch_file("test_fetch", URL, cache_key="other")
    with pytest.raises(ValueError):
        fetch.fetch_file(
            "test_fetch", URL, cache_key="other", mimetypes=["application/pdf"]
        )


def test_fetch_file_metadata(lakehouse):
    (entity,) = fetch.fetch_file(
        "test_fetch", URL, cache_key="key", title="Authorities", date=date(2026, 1, 1)
    )
    checksum = entity.first("contentHash")
    path = f"{META_PREFIX}/{hash_data('key')}.json"
    meta = json.loads(get_archive("test_fetch").get_data(checksum, path))
    assert meta["url"] == meta["sourceUrl"] == URL
    assert meta["content_hash"] == checksum
    assert meta["name"] == meta["key"] == "all-authorities.csv"
    assert meta["mimetype"] == "text/csv"
    assert meta["title"] == "Authorities"
    assert meta["date"] == "2026-01-01"

    # extra data takes precedence
    fetch.fetch_file("test_fetch", URL, cache_key="other", name="other.csv")
    path = f"{META_PREFIX}/{hash_data('other')}.json"
    meta = json.loads(get_archive("test_fetch").get_data(checksum, path))
    assert meta["name"] == "other.csv"
