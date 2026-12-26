# Sakshya · Multilingual RAG Lab

**Evidence-Aware Multilingual RAG for Reliable Indian-Language QA**

**Sakshya (साक्ष्य)** means *evidence*. The project explores when a question-answering system should answer and when it should abstain. It compares four approaches on English and Hindi questions. Inspect the evidence behind an answer, switch modes on the same case and see how the choice changes accuracy and abstention.

[**Live demo on Vercel**](https://sakshya-multilingual-rag.vercel.app/) · [Study supplement](docs/Study_Supplement_Expanded.pdf) · [Notebook](experiments/SAKSHYA_RAG_Experiments.ipynb) · [XQuAD results](dist/xquad_modes.csv) · [Synthetic results](dist/synthetic_modes.csv)

![Study explorer showing the reference answer and the cited XQuAD passage](screenshots/Sakshya.jpg)

## Explore Sakshya

[Open Sakshya](https://sakshya-multilingual-rag.vercel.app/) without signing in. The production site serves the prebuilt `dist/` directory from `main` using `vercel.json`. It supports saved answers, English and Hindi passage search and the results dashboard. Live model generation requires the separate local service.

### Run locally

Open **dist/index.html** in a browser after downloading and extracting the repository. The saved study runs offline without an API key. To serve the same interface locally, use Python 3.11 or later.

```sh
python server.py
```

Open http://127.0.0.1:8080 in your browser.

1. In **Study explorer**, compare LLM, same-language RAG, multilingual RAG and evidence-aware RAG for a single question. The 120 cases contain 480 saved predictions including failures.
2. In **Ask & search**, search English and Hindi passages by keyword. The browser ranks passages using query term overlap weighted by inverse document frequency. The index includes titles and dataset questions. This search is separate from the evaluation retriever.
3. In **Results**, filter by language and download the metric tables. Synthetic conditions pool both languages.

| Hindi passage search | Correct abstention |
| --- | --- |
| ![Hindi keyword search](screenshots/Hindi_Search.jpg) | ![Insufficient evidence in the Navira example](screenshots/Abstention.jpg) |

All screenshots show the local browser preview. The recorded Navira response illustrates a case where the evidence did not contain the requested code.

## 📁 Project Structure

```text
sakshya-multilingual-rag/
├── .gitignore                            # Local logs, secrets and caches
├── vercel.json                           # Publish the prebuilt dist folder on Vercel
├── README.md                             # Setup, evaluation and diagrams
├── dist/                                 # Browser interface and study data
│   ├── app.js                            # Question filters, search and charts
│   ├── docs.js                           # Bilingual XQuAD passage index
│   ├── index.html                        # Application entry point and styles
│   ├── rows.js                           # 480 recorded predictions
│   ├── synthetic_condition.csv           # Scores by evidence condition
│   ├── synthetic_language.csv            # Synthetic results by language
│   ├── synthetic_modes.csv               # Synthetic results by mode
│   ├── tables.js                         # Five dashboard summary tables
│   ├── xquad_language.csv                # XQuAD scores by language
│   └── xquad_modes.csv                   # XQuAD scores by mode
├── docs/                                 # Study figures and documentation
│   ├── Study_Supplement_Expanded.pdf     # Results and four application views
│   ├── architecture.dot                  # Original architecture drawing source
│   ├── architecture.png                  # Original architecture figure
│   ├── comparison.png                    # Notebook performance comparison
│   ├── workflow.dot                      # Original workflow drawing source
│   └── workflow.png                      # Original workflow figure
├── experiments/                          # Research inputs and evaluation
│   ├── SAKSHYA_RAG_Experiments.ipynb      # Colab study and scoring code
│   ├── RAG_Project.zip                   # Original notebook input archive
│   ├── config.json                       # Model revision, seed and sample IDs
│   ├── errors.csv                        # Three failed XQuAD runs
│   └── review.csv                        # Manual review template
├── prepare.py                            # Build browser data from study exports
├── requirements.txt                      # Local inference dependencies
├── screenshots/                          # Application screenshots
│   ├── Abstention.jpg                    # Insufficient evidence example
│   ├── Hindi_Search.jpg                  # Hindi keyword search
│   ├── Metrics.jpg                       # Results dashboard
│   └── Sakshya.jpg                       # Study explorer and citations
├── server.py                             # Local web server and inference API
├── src/                                  # Retrieval and generation code
│   ├── live_adapter.py                   # Gemini adapter and E5 retrieval
│   ├── local_adapter.py                  # Local Qwen generation and verification
│   └── pipeline.py                       # Mode routing and evidence checks
└── tests/                                # Offline checks
    ├── test_app.py                       # Snapshot and mock inference tests
    ├── test_live_adapter.py              # Adapter response checks
    └── test_pipeline.py                  # Retrieval and abstention tests
```

## Sakshya System Architecture

```mermaid
flowchart TB
  subgraph study["Offline evaluation"]
    data[("XQuAD and synthetic cases")] --> lab["Colab notebook"]
    lab -->|Predictions and scores| files[("Study export")]
    files --> prep["prepare.py"]
  end
  subgraph web["Sakshya browser application"]
    prep --> saved[("Saved runs and metrics")]
    prep --> passages[("XQuAD passages")]
    saved --> explorer["Study explorer"]
    saved --> dashboard["Results dashboard"]
    passages --> search["Keyword search"]
    ui["Sakshya"] --> explorer
    ui --> dashboard
    ui --> ask["Ask and search"]
    ask --> search
  end
  subgraph local["Optional local inference"]
    api["server.py"] --> core["pipeline.py"]
    core -->|Retrieval modes| e5["Multilingual E5"]
    e5 -->|Ranked passages| model["Qwen2.5 via LocalAdapter"]
    core -->|LLM only| model
    passages --> e5
    model --> response["Answer or abstention"]
  end
  ask -.->|Local model enabled| api
  classDef store fill:#106653,color:#fff,stroke:#47caab
  classDef service fill:#204979,color:#fff,stroke:#77a9e1
  classDef ai fill:#62418c,color:#fff,stroke:#c19ee6
  class data,files,saved,passages store
  class lab,prep,api,core,ui service
  class e5,model ai
```

The notebook evaluates the four approaches and exports predictions and scores. [prepare.py](prepare.py) reads the exported records, checks their keys against the audit files and builds the browser snapshots. The web interface reads those snapshots without loading a model. The dashed connection is available only when the local [Python service](server.py) starts with the model enabled.

## How Sakshya Answers Questions

```mermaid
flowchart TD
  q(["English or Hindi question"]) --> mode{"Which mode?"}
  mode -->|LLM| plain["Generate without retrieval"]
  mode -->|RAG| same["Same-language passages"]
  mode -->|Multilingual or evidence-aware| both["English and Hindi passages"]
  same --> rank["Rank passages with E5"]
  both --> rank
  rank --> found{"Any passages?"}
  found -->|No| stop(["Abstain"])
  found -->|Yes| guard{"Evidence-aware mode?"}
  guard -->|No| direct["Generate from retrieved passages"]
  subgraph checks["Evidence checks"]
    assess{"Relevant, sufficient and consistent?"}
    assess -->|Yes| draft["Generate from selected passages"]
    draft --> valid{"Answer with valid citation IDs?"}
    valid -->|Yes| verify{"Supported and on topic?"}
  end
  guard -->|Yes| assess
  assess -->|No| stop
  valid -->|No| stop
  verify -->|No| stop
  verify -->|Yes| cited(["Return cited answer"])
  plain --> result(["Return model response"])
  direct --> result
  classDef check fill:#263d62,color:#fff,stroke:#82abdf
  classDef ok fill:#106653,color:#fff,stroke:#47caab
  classDef warn fill:#933716,color:#fff,stroke:#ffad77
  class mode,found,guard,assess,valid,verify check
  class result,cited ok
  class stop warn
```

[The pipeline](src/pipeline.py) routes questions according to the selected mode.

| Mode | Passages supplied to the generator | Decision |
| --- | --- | --- |
| LLM | None | Generate directly from model knowledge. |
| RAG | Same language as the question | Generate from the highest-ranked passages. |
| Multilingual | English and Hindi candidates | Rank both languages together before generation. |
| Evidence-aware | Selected relevant passages from both languages | Check sufficiency and conflicts, then validate citations and verify the answer. |

Retrieval modes abstain if no passages are returned. In evidence-aware mode, missing or out-of-set citations also trigger abstention. Invalid response schemas can cause execution errors, which are counted separately. The study used up to five passages for XQuAD and three for synthetic cases.

## Sakshya Study Results · 25 December 2026

The preliminary study used ten XQuAD question pairs across English and Hindi, plus 100 synthetic cases. Each mode ran on the same 120 cases. Of 480 executions, 477 completed. Three Hindi XQuAD runs failed citation schema validation and remain in the scores.

| Mode | XQuAD exact match | Token F1 | Synthetic overall | Answerable accuracy | Correct abstention |
| --- | ---: | ---: | ---: | ---: | ---: |
| LLM | 5% | 8.31% | 0% | 0% | 0% |
| RAG | 25% | 37.81% | 9% | 15% | 0% |
| Multilingual | 25% | 42.14% | 32% | 53.33% | 0% |
| Evidence-aware | 20% | 36.22% | 34% | 35% | 32.50% |

The original comparison figure from notebook Cell 18 shows the two datasets separately.

![Performance by mode and dataset](docs/comparison.png)

Evidence-aware RAG answered 21 of 60 answerable synthetic cases correctly and declined 13 of 40 unanswerable cases correctly. All 13 came from insufficient evidence. It missed all 20 conflicts. Multilingual RAG answered 32 of 60 correctly and never abstained.

On XQuAD, both modes cited an aligned passage in 14 cases. Citation hit was 14/15 for evidence-aware and 14/18 for multilingual because their coverage differed. Citation ID overlap alone cannot establish factual support. Hindi exact match was zero across modes. Manual semantic and citation review remains open.

![Evaluation dashboard](screenshots/Metrics.jpg)

## Reproduce or inspect the study

- The [Colab notebook](experiments/SAKSHYA_RAG_Experiments.ipynb) retains the study code. Execution outputs and session metadata were cleared for distribution. Supply the unchanged [input archive](experiments/RAG_Project.zip) when prompted. The notebook checks its SHA-256 digest before extracting it.
- [Runtime configuration](experiments/config.json) records the model revision, seed and sample IDs. [Errors](experiments/errors.csv) and the [manual review template](experiments/review.csv) support error analysis.
- The dist folder includes the prebuilt application, response snapshot, passage index and CSV summaries. To rebuild the JS snapshots from the original study export, extract that export into a sibling directory named study and run python prepare.py from the repository root. Keep the original raw logs private.

## Testing Sakshya

```sh
python -m unittest discover tests
```

The 19 offline checks cover the pipeline, adapter contract, saved data and mock inference. The model weights are excluded. A passing test suite does not establish answer quality.

## Optional local model

From this directory use Python 3.11+ in a virtual environment, install with `python -m pip install -r requirements.txt`, then run `python server.py --model`. Open http://127.0.0.1:8080 and choose a local mode under Ask & search. Initial use requires network access and space for Qwen2.5-1.5B-Instruct and multilingual-e5-small. CPU inference may be slow. The supplied adapter writes raw model responses to raw.jsonl locally. Keep it private. For static exploration use `python server.py` without model dependencies.

The loopback demo uses the supplied Python pipeline and adapters on XQuAD passages, with language inferred from Devanagari. It does not reproduce every Colab runtime patch. Generated answers do not update study data. Model weights are excluded. Local inference remains unverified. The hosted version runs only the standalone app.


## Dataset credit

Data source: XQuAD, Artetxe, Ruder and Yogatama (2020), English and Hindi subsets supplied with the study, https://github.com/google-deepmind/xquad . Synthetic cases supplied by the project author. Retain applicable source terms. Preliminary study with 3 failed runs and pending manual review.
