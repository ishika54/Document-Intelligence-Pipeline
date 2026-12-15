# Document-Intelligence-Pipeline

An end-to-end AI-powered document processing system designed to extract structured information from complex commercial contracts and convert unstructured PDF documents into validated JSON records.

## Overview

This project explores how Large Language Models (LLMs) can automate information extraction from legal and commercial documents. Using the **Contract Understanding Atticus Dataset (CUAD)**, the pipeline aims to identify key contractual clauses, extract relevant information, validate outputs against predefined schemas, and evaluate extraction performance against human-annotated ground truth.

The goal is to develop a reliable and reproducible document intelligence workflow that combines document parsing, LLM-based extraction, structured data validation, and quantitative evaluation.

## Key Objectives

- Process and extract text and structural information from PDF contracts.
- Identify relevant contractual clauses across predefined categories.
- Generate structured JSON outputs using LLMs.
- Validate extracted information using Pydantic schemas.
- Preserve supporting evidence and source references for extracted values.
- Evaluate extraction quality using precision, recall, and F1-score.
- Analyze performance, latency, and cost across different parsing and extraction approaches.

## Technology Stack

- **Language:** Python
- **Dataset:** CUAD
- **Document Parsing:** Docling, LlamaParse
- **LLM Integration:** OpenAI / Anthropic API
- **Structured Outputs:** Pydantic
- **Database:** DuckDB
- **API:** FastAPI
- **Testing:** Pytest
- **Containerization:** Docker
- **Observability:** Arize Phoenix

## Evaluation

The pipeline will be evaluated against CUAD annotations using:

- Field-level Precision, Recall, and F1-score.
- Exact Match Accuracy.
- Evidence extraction accuracy.
- Schema validation success rate.
- Processing latency and API cost.

Experiments will investigate the trade-offs between document parsers, extraction strategies, and LLM models.

## Project Status

<badge color="warning">In Development</badge>

The project is being developed incrementally, beginning with dataset exploration and baseline document extraction, followed by structured validation, evaluation, experimentation, and API deployment.

## Expected Outcome

A reproducible document intelligence pipeline capable of transforming unstructured commercial contracts into structured, validated, and traceable information, with measurable extraction quality and documented engineering trade-offs.
