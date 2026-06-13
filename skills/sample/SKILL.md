---
name: sample-agent
display_name: Sample Agent Template
version: 1.0.0
status: verified
description: >
  Template for defining an agent skill in this framework.
  Each skill has SKILL.md metadata, workflow definition, and parameter constraints.
primitives:
  entry: POST /v1/chat/completions
  model: deepseek-v4-flash
  temperature: 0.3
  max_tokens: 4000
dependencies:
  - llm-api
---
