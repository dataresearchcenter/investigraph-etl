from structlog.testing import capture_logs

from investigraph.model import Config
from investigraph.model.config import get_config
from investigraph.model.mapping import QueryMapping


def test_config(ec_meetings: Config):
    config = ec_meetings
    assert config.dataset.name == "ec_meetings"
    assert config.dataset.prefix == "ec"
    assert len(config.extract.sources) == 3
    assert config.transform.handler.endswith("ec_meetings/transform.py:handle")

    config = get_config("./tests/fixtures/ec_meetings/config.yml")
    assert config.dataset.name == "ec_meetings"
    assert len(config.extract.sources) == 3
    assert config.transform.handler.endswith("ec_meetings/transform.py:handle")

    func = config.transform.get_handler()
    assert callable(func)


def test_config_gdho(gdho: Config):
    config = gdho
    assert config.dataset.name == "gdho"
    assert config.dataset.prefix == "gdho"
    assert len(config.extract.sources) == 1
    assert isinstance(config.transform.queries, list)
    assert isinstance(config.transform.queries[0], QueryMapping)
    assert len(config.transform.queries) == 1
    assert config.transform.handler == "investigraph.logic.transform:map_ftm"

    func = config.transform.get_handler()
    assert callable(func)


def test_config_pandas_merge():
    config = Config.from_yaml_str("""
name: test
extract:
  pandas:
    read:
      handler: read_excel
      options:
        skiprows: 1
  sources:
    - uri: uri1
      pandas:
        read:
          options:
            skiprows: 2
    - uri: uri2
      pandas:
        read:
          handler: read_csv
    """)
    assert config.extract.pandas.read.handler == "read_excel"
    assert config.extract.pandas.read.options["skiprows"] == 1
    assert config.extract.sources[0].pandas.read.handler == "read_excel"
    assert config.extract.sources[0].pandas.read.options["skiprows"] == 2
    assert config.extract.sources[1].pandas.read.handler == "read_csv"
    assert config.extract.sources[1].pandas.read.options["skiprows"] == 1


def test_config_legacy_stages():
    with capture_logs() as logs:
        config = Config.from_yaml_str("""
name: test
load:
  uri: leveldb://data.db
export:
  index_uri: ./index.json
    """)
    assert config.dataset.name == "test"
    assert not hasattr(config, "load")
    assert not hasattr(config, "export")
    warnings = [log["event"] for log in logs if log["log_level"] == "warning"]
    assert len(warnings) == 2
    assert "`load`" in warnings[0]
    assert "`export`" in warnings[1]
