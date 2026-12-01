# Parallelization

!!! info "Release notes"
    Since **investigraph 0.7** the command line interface is the only way to trigger workflow runs. Prior versions used [prefect.io](https://prefect.io) to enable multiple workers for parallel processing, but we decided to simplify the stack and dropped `prefect` completely.

As the different stages of a pipeline can be executed separately via the [command line ](./cli.md) and use streaming input / output, parallelization (multi-processing) of tasks is possible with a 3rd party tool, for example [GNU Parallel](https://www.gnu.org/software/parallel/sphinx.html)


!!! tip
    To avoid repetitive `-c ./path/to/config.yml` flag, set the config file globally via environment variable `INVESTIGRAPH_CONFIG`.


## Run a complete pipeline in parallel

This is a starting point, `parallel` provides lots of options to improve efficiency based on the specific workflow:

    investigraph extract | parallel --pipe --round-robin --line-buffer investigraph transform | parallel --pipe --round-robin --line-buffer investigraph load

!!! warning "Use shared stores that can handle parallel writes"
    - When using the `load` stage together with `parallel` as in the example above, use a shared lakehouse journal that can handle parallel writes (e.g. `LAKEHOUSE_JOURNAL_URI=postgresql://...`, see [ftm-lakehouse](https://github.com/dataresearchcenter/ftm-lakehouse))
    - The `load` stage doesn't rebuild the dataset exports. Do this afterwards via `ftm-lakehouse -d <dataset> make`
    - Don't rely on the default in-memory runtime cache. If you need caching (e.g. storing intermediate contextual data during runtime), set a proper shared cache via the environment `INVESTIGRAPH_CACHE_URI` (e.g. `redis://localhost`)

## Tweaking

- Use `-j` flag for number of processes to spawn (defaults to all threads)
- Use `-N` flag for batch size
- Use `--roundrobin`
