# Load

The transformed [entities](../concepts/entity.md) from the _transform_ stage are written to the dataset's entity store in the [ftm-lakehouse](https://github.com/dataresearchcenter/ftm-lakehouse), where they are aggregated and later exported in the [_export stage_](export.md).

## Fragments

One essential feature from the underlying [followthemoney toolkit](../stack/followthemoney.md) is the so called "entity fragmentation". This means, pipelines can output *partial* data for a given entity and later merge them together. For example, if one data source has information about a `Person`s birth date, and another has information about the nationality of this person, the two different pipelines would produce two different fragments of the same [entity](../concepts/entity.md) that are aggregated at a later stage. [Read more about the technical details here.](https://followthemoney.tech/docs/fragments/)

## Configure

The load stage has no configuration within the `config.yml`. The location of the lakehouse is set via environment:

    LAKEHOUSE_URI=s3://my-bucket/lakehouse

Entities for a dataset end up in `<LAKEHOUSE_URI>/<dataset>/`. Refer to the [ftm-lakehouse settings](https://github.com/dataresearchcenter/ftm-lakehouse) for more options (e.g. a persistent journal via `LAKEHOUSE_JOURNAL_URI`).

!!! info "Legacy configuration"
    Prior versions allowed a `load` key in the `config.yml` (store `uri` and custom `handler`). This is ignored now, and a warning is logged if it is still present.

### Other storage backends

To write entities somewhere else than the lakehouse, use the [command line](../run/cli.md) and pipe the output of the _transform_ stage into any other tool:

    investigraph extract -c config.yml | investigraph transform -c config.yml > entities.ftm.json

#### ::: investigraph.logic.load
