# Sakshya · Multilingual RAG Lab

**Evidence-Aware Multilingual RAG for Reliable Indian-Language QA**

When should a question answering system decline to answer? Sakshya compares four approaches on English and Hindi questions. Inspect the evidence behind an answer, switch modes on the same case and see how the choice changes accuracy and abstention.

[Study supplement](docs/Study_Supplement_Expanded.pdf) · [Notebook](experiments/RAG_Experiments_SemIII.ipynb) · [XQuAD results](dist/xquad_modes.csv) · [Synthetic results](dist/synthetic_modes.csv)

![Study explorer showing the reference answer and the cited XQuAD passage](screenshots/Sakshya.jpg)

## Run the demo

Open **dist/index.html** in a browser after downloading and extracting the repository. The saved study runs offline without an API key. To serve the same interface locally, use Python 3.11 or later.

```sh
python server.py
```

Open http://127.0.0.1:8080 in your browser. The [private hosted preview](https://sakshya-rag-lab-008885.amberbag4096.chatgpt.site) requires owner access. Reviewers can use the offline copy.

1. In **Study explorer**, compare LLM, same-language RAG, multilingual RAG and evidence-aware RAG for a single question. The 120 cases contain 480 saved predictions including failures.
2. In **Ask & search**, search English and Hindi passages by keyword. The browser ranks passages using query term overlap weighted by inverse document frequency. The index includes titles and dataset questions. This search is separate from the evaluation retriever.
3. In **Results**, filter by language and download the metric tables. Synthetic conditions pool both languages.

| Hindi passage search | Correct abstention |
| --- | --- |
| ![Hindi keyword search](screenshots/Hindi_Search.jpg) | ![Insufficient evidence in the Navira example](screenshots/Abstention.jpg) |

All screenshots show the local browser preview. The recorded Navira response illustrates a case where the evidence did not contain the requested code.

## System architecture

![Study inputs, offline evaluation, saved data, browser interface and optional local service](docs/architecture.png)

The notebook evaluates the four approaches and exports predictions and scores. [prepare.py](prepare.py) reads the exported records, checks their keys against the audit files and builds the browser snapshots. The web interface reads those snapshots without loading a model. The dashed connection is available only when the local [Python service](server.py) starts with the model enabled.

## Question answering workflow

![Evidence-aware workflow from retrieval to a cited answer or abstention](docs/workflow.png)

[The pipeline](src/pipeline.py) routes questions according to the selected mode.

| Mode | Passages supplied to the generator | Decision |
| --- | --- | --- |
| LLM | None | Generate directly from model knowledge. |
| RAG | Same language as the question | Generate from the highest-ranked passages. |
| Multilingual | English and Hindi candidates | Rank both languages together before generation. |
| Evidence-aware | Selected relevant passages from both languages | Check sufficiency and conflicts, then validate citations and verify the answer. |

Retrieval modes abstain if no passages are returned. In evidence-aware mode, missing or out-of-set citations also trigger abstention. Invalid response schemas can cause execution errors, which are counted separately. The study used up to five passages for XQuAD and three for synthetic cases.

[Architecture diagram source](docs/architecture.dot) · [Workflow diagram source](docs/workflow.dot)

## Results from 25 December 2026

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

- The [Colab notebook](experiments/RAG_Experiments_SemIII.ipynb) retains the study code. Execution outputs and session metadata were cleared for distribution. Supply the unchanged [input archive](experiments/RAG_Project.zip) when prompted. The notebook checks its SHA-256 digest before extracting it.
- [Runtime configuration](experiments/config.json) records the model revision, seed and sample IDs. [Errors](experiments/errors.csv) and the [manual review template](experiments/review.csv) support error analysis.
- The dist folder includes the prebuilt application, response snapshot, passage index and CSV summaries. To rebuild the JS snapshots from the original study export, extract that export into a sibling directory named study and run python prepare.py from the repository root. Keep the original raw logs private.

## Tests

```sh
python -m unittest discover tests
```

The 19 offline checks cover the pipeline, adapter contract, saved data and mock inference. The model weights are excluded. A passing test suite does not establish answer quality.

## Optional local model

From this directory use Python 3.11+ in a virtual environment, install with `python -m pip install -r requirements.txt`, then run `python server.py --model`. Open http://127.0.0.1:8080 and choose a local mode under Ask & search. Initial use requires network access and space for Qwen2.5-1.5B-Instruct and multilingual-e5-small. CPU inference may be slow. The supplied adapter writes raw model responses to raw.jsonl locally. Keep it private. For static exploration use `python server.py` without model dependencies.

The loopback demo uses the supplied Python pipeline and adapters on XQuAD passages, with language inferred from Devanagari. It does not reproduce every Colab runtime patch. Generated answers do not update study data. Model weights are excluded. Local inference remains unverified. The hosted version runs only the standalone app.


## Dataset credit

Data source: XQuAD, Artetxe, Ruder and Yogatama (2020), English and Hindi subsets supplied with the study, https://github.com/google-deepmind/xquad . Synthetic cases supplied by the project author. Retain applicable source terms. Preliminary study with 3 failed runs and pending manual review.
