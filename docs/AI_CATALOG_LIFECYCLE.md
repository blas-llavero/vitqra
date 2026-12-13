# Provider catalog lifecycle

All implemented and future AI providers must refresh their available-model inventory on application startup when already configured and authorized, independent of which provider is selected. This requirement does not authorize new accounts, paid requests, new network hosts, credential sharing or model downloads. Catalog refresh is distinct from inference, installation and automatic ranking. Run only one bounded refresh per provider at launch; also refresh after explicit sign-in, account/server change or manual refresh. Do not block the initial UI. Expose loading, available, empty, unauthorized or unavailable states; on failure do not treat stale metadata as current eligibility. Never replace a manually selected unavailable model silently. Apply the research-first selection policy to the current eligible list; update capability rankings separately from availability when verified new information is available. Unknown capabilities remain unranked rather than assumed superior.

## Current implementation

- ChatGPT: official account-specific /v1/models query with the existing authorized session, renewed if needed; implemented in source at workspace launch and after successful explicit sign-in. No catalog inference test or usage reservation. No general ChatGPT research inference enabled. Single account registration only.
- Local llama.cpp: existing local fixed model.gguf provisioning and configuration checks run at workspace setup; only the explicitly enabled, reviewed file is eligible, with SHA-256 verification before inference. There is not yet a multi-model GGUF registry or online catalog. Never scan arbitrary files or auto-download weights.
- Ollama: the [development adapter](OLLAMA.md) supports a configured server. For an explicitly configured and authorized local or self-hosted instance, use its GET /api/tags endpoint to list installed models. The API returns installed model metadata, not every downloadable model in the public library. Do not discover arbitrary LAN servers, connect to unknown hosts, download models, or start cloud inference. Review transport security and server identity before implementation.
- Other providers: not connected; implement catalog lifecycle for each only after its authorization, transport, privacy, licensing and cost review. If no safe supported listing endpoint exists, report unsupported and use a reviewed manual list instead of scraping or guessing.

All providers must keep the existing no-paid-API-fallback policy. Startup must not transmit challenge content, conversations, patient records, notes or other research content. Do not publish local account metadata or model weights. Preserve existing licenses and attribution.

## Acceptance

Test cold launch without registration (no catalog network call), valid authorized registration with Local AI selected (one catalog request), expired session with allowed refresh, revoked scope, sign-in followed by automatic catalog load, failed network, empty list, duplicate initialization and manual retry. Confirm no inference or counter increment, no unexpected downloads and no change to research gates. Local GGUF verification and future Ollama/other adapters need separate validation. No Android or Unity execution was performed for this source change.

References:
- https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
- https://docs.ollama.com/api/tags

## Automatic research-quality selection

At each process launch, separately from the authorized account catalog, the ChatGPT adapter attempts one bounded unauthenticated request to the official public model-selection guide's Markdown representation. This new fixed public origin is used only for capability metadata, with HTTPS, no redirects, 12-second timeout, 512 KiB cap and no account token or research payload. The parser accepts only a unique plain Markdown Research decisions table row containing a bounded ordered list of GPT display names. The live account catalog must contain an exact, unique name match; only the authorized slug is returned. Unknown, ambiguous or unsupported names are skipped. Incompatible markup, unavailable Markdown or network failure leaves the reviewed bundled ID ranking in use. Official documentation is not a stable ranking API and the live Markdown representation has not been verified against this parser. No automatic inference, model downloads, code execution, account changes or paid billing. The best eligible automatic slug is resolved whenever needed from current metadata; the account card shows the resolved name once the catalog is ready. Manual selection during the session is preserved. No ranking or selection is persisted across launches.

For Ollama, llama.cpp and future providers, startup selection must consider reviewed research capability, actual installed/authorized models, license, device memory and context support, not just parameter count, model age or catalog order. Where a trustworthy machine-readable recommendation is unavailable, use a maintained reviewed ranking and explicitly distinguish it from live guidance. No universal cross-provider score is claimed. Those adapters and their capability sources are pending. Preserve provider preference; never switch providers to find a stronger model without authorization. No automatic paid benchmarking. Re-evaluate when supported provider metadata changes, and never override an explicit manual choice.

Tests: synthetic guide fixtures for exact and ambiguous matching, future labels, unavailable models, malformed input, duplicate rows, size bounds and fallback. Run VITQRA > Run Research Model Selection Checks. No Unity execution, live account or headset test performed.

## Ollama development extension

Ollama now refreshes a provisioned, authorized private HTTPS server catalog at workspace launch, resolves the highest reviewed installed digest, and supports bounded educational drafts. Dynamic capability rankings, runtime endpoint configuration and live verification are pending. See [OLLAMA.md](OLLAMA.md).
