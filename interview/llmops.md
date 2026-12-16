# MLOps & Production RAG Notes

## Table of Contents
1. [1. LLMOps Foundations & Environment Setup](#1-llmops-foundation-and-env-setup)
2. [2. Docker 1](#2-docker-1)

---

## 1. LLMOps Foundations & Environment Setup

### LLMOps Responsibilties:
1. What to ship?
- prompts, retrieval indexes, adapters and config around a foundation model

2. How you test?
- Evaluation suites: golden datasets, LLMas-judge, red-teaming

3. What triggers change?
- Prompt edits, model swaps, retrieval changes

4. Cost and speed
- Per-token cost, time to first token, caching, budgets

5. Main risks 
- Hallucination, prompt injection, data leakage

### Prompts and Configurations as Code (PaaC, CaaC)
#### Why version prompts in Git?
- Every change has an author, a diff and a reason
- Reviewers catch risky edits before release
- Rollback is one revert away
- Evaluation results can be tied to a version
- e.g. system.v1.yaml, rag_answer.v1.yaml

## 2. Docker
