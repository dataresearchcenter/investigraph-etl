# Export

The export stage finalizes the dataset within the [ftm-lakehouse](https://github.com/dataresearchcenter/ftm-lakehouse): it updates the dataset metadata from the `config.yml`, optimizes the entity store and (re-)builds the dataset exports, including:

- `<LAKEHOUSE_URI>/<dataset>/entities.ftm.json`: the aggregated entities
- `<LAKEHOUSE_URI>/<dataset>/index.json`: the [dataset metadata](../concepts/dataset.md) with statistics

The export stage has no configuration within the `config.yml`.

!!! info "Legacy configuration"
    Prior versions allowed an `export` key in the `config.yml` (`index_uri`, `entities_uri`, `statistics_uri` and a custom `handler`), or the corresponding `--index-uri` / `--entities-uri` command line options. These are removed; a warning is logged if the `export` key is still present in the `config.yml`.

## Skip the export

Rebuilding the exports can be expensive for huge datasets. Skip it via the command line:

    investigraph run -c config.yml --no-export

The loaded entities are still persisted in the lakehouse. Rebuild the dataset later manually with the [ftm-lakehouse](https://github.com/dataresearchcenter/ftm-lakehouse) command line:

    ftm-lakehouse -d <dataset> make

::: investigraph.logic.export
