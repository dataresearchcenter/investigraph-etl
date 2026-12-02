from datetime import datetime, timezone

import pytest
from anystore.util.checksum import make_uri_key
from ftm_lakehouse import get_entities
from ftm_lakehouse.repository.factories import clear_caches
from ftmq.io import smart_read_proxies

from investigraph.logic import export, extract
from investigraph.model.config import get_config
from investigraph.model.context import DatasetContext, SourceContext
from investigraph.model.source import Source
from investigraph.model.stage import ExtractStage
from investigraph.pipeline import run

CONFIG = "./tests/fixtures/eu_authorities.local.yml"


def test_pipeline_local(lakehouse):
    run(CONFIG)
    proxies = list(get_entities("eu_authorities").query())
    assert len(proxies) == 151

    entities_uri = lakehouse / "eu_authorities" / "entities.ftm.json"
    assert entities_uri.exists()
    proxies = [p for p in smart_read_proxies(entities_uri)]
    assert len(proxies) == 151


def test_pipeline_local_customized(lakehouse):
    assert run("./tests/fixtures/eu_authorities.custom.yml")


def test_pipeline_no_export(lakehouse):
    run(CONFIG, export=False)
    assert not (lakehouse / "eu_authorities" / "entities.ftm.json").exists()
    # entities are persisted (flushed from the in-memory journal)
    clear_caches()
    proxies = list(get_entities("eu_authorities").query())
    assert len(proxies) == 151


def _source_context() -> SourceContext:
    ctx = DatasetContext(config=get_config(CONFIG))
    return next(ctx.get_sources())


def test_pipeline_incremental(lakehouse, monkeypatch):
    monkeypatch.setenv("INVESTIGRAPH_INCREMENTAL", "1")
    assert not _source_context().is_extracted()
    exported: list[datetime] = []
    handle = export.handle

    def _handle(*args, **kwargs):
        exported.append(datetime.now(timezone.utc))
        return handle(*args, **kwargs)

    monkeypatch.setattr(export, "handle", _handle)
    started = datetime.now(timezone.utc)
    run(CONFIG)
    sctx = _source_context()
    assert sctx.is_extracted()
    # tagged after the export, but with the time the source was started
    assert started <= sctx.tags.get(sctx.extract_tag) < exported[0]
    # next extraction is skipped
    assert list(sctx.extract()) == []


def test_pipeline_incremental_disabled(lakehouse):
    run(CONFIG)
    assert not _source_context().is_extracted()


def test_pipeline_incremental_extract_only(lakehouse, monkeypatch):
    # extracting (with or without limit) doesn't mark the source, only a
    # complete pipeline run does
    monkeypatch.setenv("INVESTIGRAPH_INCREMENTAL", "1")
    assert len(list(_source_context().extract(limit=10))) == 10
    assert not _source_context().is_extracted()
    assert len(list(_source_context().extract())) > 10
    assert not _source_context().is_extracted()


def test_pipeline_incremental_uri(lakehouse, monkeypatch):
    # keyed by its uri alone, the source isn't requested for its version
    monkeypatch.setenv("INVESTIGRAPH_INCREMENTAL", "1")
    monkeypatch.setattr(get_config(CONFIG).extract, "incremental_key", "uri")

    def version(self):
        raise AssertionError("source version requested")

    monkeypatch.setattr(Source, "cache_key", property(version))
    run(CONFIG)
    sctx = _source_context()
    assert sctx.is_extracted()
    assert sctx.extract_tag == f"eu_authorities/extract/{make_uri_key(sctx.source.uri)}"
    assert list(sctx.extract()) == []


def test_pipeline_incremental_unmarked(lakehouse, monkeypatch):
    # an extract handler can leave its source unmarked (e.g. not published yet)
    monkeypatch.setenv("INVESTIGRAPH_INCREMENTAL", "1")

    def handle(ctx, *args, **kwargs):
        yield from extract.handle(ctx, *args, **kwargs)
        ctx.extract_tag = None

    monkeypatch.setattr(ExtractStage, "get_handler", lambda self: handle)
    run(CONFIG)
    assert not _source_context().is_extracted()


def test_pipeline_incremental_failed(lakehouse, monkeypatch):
    # sources are not marked if their entities couldn't be persisted
    monkeypatch.setenv("INVESTIGRAPH_INCREMENTAL", "1")

    def fail(*args, **kwargs):
        raise RuntimeError("Export failed")

    monkeypatch.setattr(export, "handle", fail)
    with pytest.raises(RuntimeError):
        run(CONFIG)
    assert not _source_context().is_extracted()
