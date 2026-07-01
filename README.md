# Provenance Guard

## Overview

Provenance Guard is a Flask-based backend system that helps determine whether submitted text is likely human-written or AI-generated. The system combines two independent detection signals—a Groq LLM assessment and stylometric heuristics—to produce a confidence score instead of a simple yes/no decision.

The API accepts text submissions, generates a transparency label for readers, stores every decision in a structured audit log, supports creator appeals, and applies rate limiting to prevent abuse.

## Features

- POST /submit endpoint
- POST /appeal endpoint
- GET /log endpoint
- Groq AI detection signal
- Stylometric heuristic detection
- Confidence scoring
- Transparency labels
- Structured audit logging
- Rate limiting with Flask-Limiter
