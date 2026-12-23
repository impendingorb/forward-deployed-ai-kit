# Architecture

```mermaid
flowchart TD
    subgraph IN["1 · Ingest (approved sources only)"]
        A[Operator approves source<br/>--approved flag required] --> B[Adapters<br/>URL · file · document · YouTube · audio]
        F[No-key free APIs<br/>Jina · HN · arXiv · S2 · OpenAlex<br/>Wikipedia · GitHub public] --> B
        B --> C[SHA-256 dedupe]
        C --> D[Distill template<br/>claim · evidence · confidence<br/>behavior change · routing]
        D --> E[(Cortex index<br/>chunked TF-IDF store)]
    end

    subgraph WORK["2 · Workflow (per mission)"]
        E --> G[Search before acting<br/>cited chunks + named gaps]
        G --> H[Draft<br/>agent workflow]
        H --> I[Independent check<br/>eval checker + claim verify]
        I -->|flagged| H
        I -->|clean| J{Human approval}
        J -->|approve| K[Send / post / spend<br/>only now, only this]
        J -->|reject / edit| H
    end

    subgraph LEARN["3 · Learn (RSI loop)"]
        K --> L[Results + corrections]
        L --> D
    end

    E -.-> M[Role routing<br/>Scout · Builder · Fixer · HookLab<br/>Seller · GitHub · Cortex]
```

## Design decisions

- **Approval is structural, not a prompt.** Sources cannot enter the
  registry without `--approved`; customer-facing output cannot leave
  without a human. Both are code paths, not instructions a model can
  talk itself out of.
- **Many read, one writes, independent checker verifies.** Research and
  drafting are parallelizable; the checker never grades its own draft.
- **Stdlib-first, $0 to run.** Core ingest/search/evals need no packages,
  no API keys, no signup. Heavier adapters (Crawl4AI, Docling, yt-dlp,
  faster-whisper) and embedding search slot in behind the same CLI.
- **Dedupe before distill.** Content-hash checks mean re-ingesting an
  unchanged source costs nothing and pollutes nothing.
- **Scheduler disabled by default.** Cortex is injection-only until an
  operator approves scheduled ingest from named sources. Public,
  legitimate sources only; no login/paywall bypass, no rate-limit evasion.
- **Honest scoring.** Evals report "16/16 on our fixture set," ROI is
  labeled scenario math, demo data is labeled fictional. Proof over claims.
