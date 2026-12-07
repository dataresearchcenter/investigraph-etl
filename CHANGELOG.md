## Unreleased

### Feat

- **ci**: switch to commitizen, release workflow
- **extract**: opt in url key as cache key
- **logic/fetch**: add mimetype guard for re-fetch instead of caching unexpected
- **logic/fetch**: return file entities via shared memorious helper

### Fix

- **tags**: store ts of start at the end

### Refactor

- make lakehouse default storage, simplify pipeline

## v0.10.0 (2026-11-04)

### Feat

- **make**: publish documentation

### Fix

- **logic/fetch**: adapt new lakehouse api

## v0.9.0 (2026-08-26)

### Feat

- **logic/fetch**: add incremental skipping for downstreamers
- **logic**: add fetch helper
- **extract**: log a bit more
- **docs**: improve parallelization example
- Integrate lakehouse as optional target

### Fix

- **context**: use public url attr
- **logic/fetch**: reuse client
- **logic/fetch**: align tag key
- **logic/fetch**: get lakehouse archive properly now
- **logic/fetch**: get lakehouse archive
- lakehouse integration
- **context**: correct import
- **context**: apply changed lake accessor
- **merge**: Explicitly overwrite StatementEntity.merge

## v0.8.0 (2026-02-02)

### Feat

- **pipeline**: Add dedicated statistucs output uri

### Refactor

- Use memorious for fetch and cache logic

## v0.7.1 (2026-01-19)

### Fix

- **helpers/addresses**: Fix wrong import

## v0.7.0 (2025-11-10)

### BREAKING CHANGE

- Load to statement stores

### Feat

- Inline address helpers module from zavod
- Add more comprehensive documentation ✨
- **cli**: Add more stages and config uri via ENV
- **cli**: Add bare extract and transform

### Fix

- **extract**: Run complete pandas playbook
- **context**: Respect global extract cache settings
- **logic/extract**: Deepcopy pandas playbook
- **logic/fetch**: Temporarily fix store initialization
- erf

### Refactor

- Refactor to latest dependencies and fix some things
- 📝 [WIP] Documentation and other yolo tweaks
- 💥 Get rid of prefect and yolo refactor

### Perf

- **cache**: Properly implement extract sources caching
- Cache source runs
- **source**: Cache info HEAD requests
- Use in-memory cache for anystore

## v0.6.1 (2024-09-06)

### Feat

- **context**: Add make_fingerprint_id to context

### Fix

- **settings**: Use full uri path for default archive_uri

## v0.6.0 (2024-07-12)

### BREAKING CHANGE

- Refactor settings
- **pipeline**: Use anycache for fetch, parallelize extraction
- 🔥 Get rid of Blocks

### Feat

- **fetch**: Introduce download files logic
- **resolver**: Add get_json shorthand

### Fix

- **mapping**: Add missing config input
- **load**: Ensure dataset
- **cache**: Fix redis url
- **pipeline**: Handle missing data better
- **seed**: tweak source uri
- **model**: fix pydantic validation for Context
- **util**: improve `make_proxy` to apply cleaning

### Perf

- **pipeline**: Aggregate better for legacy ftm store
- **util**: make data_checksum more stable

## v0.5.1 (2024-01-03)

## v0.5.0 (2023-11-14)

### Fix

- **resolver**: detect if we really want to stream

## v0.4.0 (2023-10-19)

### Fix

- **util**: improve dict merging
- **transform**: ensure default dataset for mapping
- **cli**: don't add catalog uri
- **transform**: ensure dataset for entities generated from mappings
- inspect

### Perf

- **pipeline**: even more granular caching
- **pipeline**: more granular caching per stage

## v0.3.3 (2023-10-03)

### Feat

- **seed**: multi glob

### Fix

- **util**: make data_checksum serialization more stable

## v0.3.2 (2023-09-08)

### Feat

- **pipeline**: introduce seed stage
- **util**: str_or_none
- **cli**: --version

### Fix

- bumpversion
- **util**: use make_proxy from ftmq
- erf
- **aggregate**: fix schema merging

### Perf

- **context**: already merge during emitting
- **cache**: GETDEL in debug mode per default
- **pipeline**: improve requests caching

## v0.3.1 (2023-07-31)

### BREAKING CHANGE

- **pipeline**: refactor aggregation

### Fix

- **cli**: keep typer annotations in old-style syntax again
- **cli**: keep typer annotations in old-style syntax

## v0.3.0 (2023-07-28)

### BREAKING CHANGE

- WIP (config) models
- WIP implement incremental stage caching
- **cli**: run invocation

### Feat

- **model**: catalog
- **pipeline**: make ray/dask ready (without tests -.-)
- **resolver**: use checksum as cache key if not streaming
- **model**: model mappings
- **model**: Dataset as pydantic model
- **pipeline**: implement task caching
- **aggregate**: merge better
- **util**: data_checksum
- **util**: make_proxy with properties
- **util**: add more cleaning helpers
- **pipeline**: TaskContext
- **pipeline**: make all stages customizable with own code
- **util**: add clean_text helper
- **extract**: WIP start json extraction
- **pipeline**: make chunk size configurable
- **pipeline**: properly use context

### Fix

- OMFG
- make all imports absolute
- wtf
- **blocks**: make LocalFileSystemBlock uri absolute
- **cli**: fix build-catalog
- **config**: ensure prefix
- **context**: ensure proxy dataset
- **cli**: fix build-catalog
- **config**: don't cache
- **flow**: ensure flow name
- **extract**: convert pd.nan to None in a much better way
- **util**: gosh
- **extract**: better guess source pandas handlers
- **cli**: fix blocks usage via ENV
- hrmpf
- hrmpf
- **flow**: properly merge config and flow options for target urls
- **context**: fix partial fragments loader
- **model**: fix source result mimetype
- **flow**: fix chunk_size initialization
- **pipeline**: add enumeration ix to records
- **config**: use absolute paths to yaml file
- **extract**: don't fail on non-existing pd kwarg
- **extract**: pd.nan -> None
- **pipeline**: get task runner from settings
- **pipeline**: transform: ensure dataset
- **pipeline**: count better
- **context**: pass through hashable context to ensure cache uniqueness per flow run

### Perf

- **pipeline**: parallelize better

## v0.0.4 (2023-06-13)

### BREAKING CHANGE

- drop 'DATASETS_DIR'
- ♻️ 🎨 yolo

### Feat

- **pipeline**: implement fragmented fragments to allow remote fragments
- **cache**: provide optional key and optional not delete
- **extract**: plug in smart_open
- **cli**: add catalog builder

### Fix

- **inspect**: inspect nicer
- **cli**: add --index-uri as optional argument
- **config**: set default dataset title
- **extract**: stream by default for csv
- **blocks**: improve path implemention
- **docker**: hrmpf
- **logic**: fix module discovery -.-
- **pipeline**: use default block from env var
- **pipeline**: fix config mergin
- **docker**: fix prod image

## v0.0.3 (2023-06-08)

### BREAKING CHANGE

- refactor dataset blocks

### Feat

- **load**: add ftm store target
- **cli**: inspect dataset configuration and pipeline
- **pipeline**: allow run only based on config file
- **pipeline**: cache fetch task based on head request
- **cli**: add data reset command
- **pipeline**: export dataset metadata to index uri
- **pipeline**: retrieve datasets via block
- **cli**: implement flow run options

### Fix

- **docker**: fix entrypoint
- **context**: get default fragments uri from run_id
- **config**: get_config without dataset when config path is given
- **config**: adjust parse function discovery
- **extract**: pandas: use dtype = str per default
- **config**: adjust parse function discovery
- **config**: adjust parse function discovery
- **build**: fix blocks module discovery
- **cli**: fix add-block command
- **datasets**: ec_meetings: ensure proxy ids before adding properties

### Refactor

- **pipeline**: improve dataset block logic, add cli command for creating github blocks

## v0.0.2 (2023-05-31)

### Feat

- **datasets**: add gdho
- **datasets**: add eu_authorities
- **extract**: add csv option to pandas loading
- **aggregate**: add ftm store aggregation

### Fix

- **model**: make source name optional, use uri fallback
- **model**: add dataset prefix to context
