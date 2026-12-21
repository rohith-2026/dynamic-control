# Local model catalog checklist

## Scope

- [x] Add a curated 100-entry Ollama model catalog to the existing model registry.
- [x] Mark catalog candidates separately from installed models. Catalog entries never trigger a model download.
- [x] Merge candidates with the existing Ollama profile inventory without duplicating model IDs.
- [x] Display installed count, RAM-eligible count, availability and RAM floor in the Models screen.
- [x] Gate installed Ollama model selection and routing on current available RAM. For installed models, the provisional floor uses Ollama's reported weight size plus 1.5 GiB runtime headroom.
- [x] Keep existing Gemini and NVIDIA model settings and credentials in `.env`; do not copy credentials into code or documentation.
- [x] Default new UI sessions to private, local-only inference. Cloud routing remains configured and can be explicitly enabled by turning Private inference off.
- [x] Preserve the existing OpenJarvis agent framework and adaptive router.

## Operator checklist

- [ ] Start Ollama and confirm `http://127.0.0.1:11434/api/tags` returns installed models.
- [ ] Open **Models** and refresh inventory to read current installed and RAM-eligible counts.
- [ ] Choose only an installed model marked eligible for available RAM. Catalog-only names are suggestions; confirm a tag with `ollama show <model:tag>` before manually downloading it.
- [ ] Keep **Private inference** on to avoid cloud API usage. Turn it off only when a Gemini or NVIDIA request is intended; that may incur provider charges.
- [ ] Recheck the inventory after installing a model or changing available system memory.

## Limits

The 100 entries are catalog options, not 100 downloaded or verified-on-this-machine models. Ollama tags and model requirements can change. Catalog RAM floors are approximate; live admission checks use actual installed weight size plus provisional runtime headroom. Available RAM and installed counts are read dynamically from the host.
