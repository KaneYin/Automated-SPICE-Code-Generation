# Literature survey: retrieval for repair feedback (2026-12-04)

Searches: web search (standard + extended), arXiv pages. One file for all; each entry: claim, relevance, URL.

## Retrieval for code repair / API misuse

- **RTLFixer** (Tsai, Liu, Ren; DAC 2024). ReAct agent plus a retrieval database of human expert guidance keyed by compiler error, for Verilog syntax errors. Fixes ~98.5% of compilation errors in a 212-item set from VerilogEval; pass@1 +32.3% (Machine) / +10.1% (Human). Extending to logic errors gave limited gains. Relevance: retrieval keyed by error class. https://arxiv.org/abs/2311.16543
- **DSrepair** (2025). KG built from API docs; KG-RAG for API knowledge plus bug knowledge enrichment in repair prompts; DS-1000. Relevance: API-knowledge retrieval at repair time. https://www.arxiv.org/pdf/2502.09771
- **Jain et al., "On Mitigating Code LLM Hallucinations with API Documentation"** (ICSE 2025 SEIP). Doc-augmented generation helps rare APIs, can hurt common ones via irrelevant retrievals; suggests triggering retrieval only when needed (API index check or model confidence). Relevance: our gate. https://arxiv.org/abs/2407.09726
- **SMCFixer** (2025). Slices code to the error, retrieves documentation with a fine-tuned MiniLM retriever, for Solidity compile errors after version migration. https://arxiv.org/html/2508.10517v1
- **WARP** (2025). Structured error context from compiler output plus web-augmented retrieval. https://arxiv.org/html/2509.25192v1
- **RING** (Joshi et al., AAAI 2023). Repair with diagnostics, few-shot example selection, candidate ranking. https://arxiv.org/abs/2208.11640
- **CodeRAG-Bench** (2024/NAACL Findings 2025). Retrieval helps when good context is found; retrievers struggle, models may not integrate long context. https://arxiv.org/abs/2406.14497

## Grep vs embeddings for code

- Secondhand accounts: Claude Code tried embedding RAG (Voyage) and moved to agentic grep/glob search; reasons given include staleness and chunking. https://smartscope.blog/en/ai-development/practices/rag-debate-agentic-search-code-exploration/
- Source-code study of eleven coding agents (2026) lists Claude Code retrieval as ripgrep + on-demand reads. https://arxiv.org/pdf/2609.00006
- Cursor keeps a semantic index; self-reported ~12.5% average gain (talk summary). https://ai.engineer/talks/zKk7sDMGDEQ-benchmarking-semantic-code-retrieval-on-claude
- Deep agentic search empirical study (2026): semantic search risks similar-but-irrelevant passages; agentic search imports raw output. https://arxiv.org/pdf/2608.01507

## Analog / SPICE

- **AnalogRetriever** (2026). Cross-modal netlist/schematic/text retriever; RAG of example circuits into AnalogCoder at generation; 24 tasks, 8 models, avg pass 62.0% -> 67.6%. No leakage control stated, no token costs. Not our target (generation-stage, example retrieval). https://arxiv.org/html/2604.23195v1
- **AMSnet-KG** (2024). KG-RAG over netlists for AMS generation. https://arxiv.org/abs/2411.13560
- **SPICEAssistant** (2025). RAG over datasheets for SMPS design with SPICE. https://arxiv.org/html/2507.10639v1
- **MenTeR** (2025). Diagram-aware RAG for RF/analog netlists. https://arxiv.org/html/2505.22990v2

## Gap this project tests

None of the above retrieves from the evaluation harness itself. In AnalogCoder-Pro a large share of "API" failures are raised by the appended checker, whose source the harness already has; the cheapest retrieval is grep over that source.
