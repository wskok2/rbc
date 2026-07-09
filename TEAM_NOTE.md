# 30/60/90 priorities if you were hired tomorrow to lead 4 engineers on this platform. Be specific.
## Fist 30 days - Fixing the foundations, Slow down to speed up

**1-on-1s & Team Dynamics**: Conduct deep-dive 1-on-1s with all 4 engineers to map individual strengths, cognitive loads, and current delivery blockers. Understand the organisation process flow, understand and reason each checkpoints. 
**System & Architecture Review**: Audit the existing data pipeline architecture, focusing on reliability bottlenecks, error handling strategies (e.g., swallowed exceptions identified in loaders), and environment parity. Understand the organisation's architecture, mapped out upstream data source and downstream applications.
**Data Quality Assessment**: Evaluate the implementation of the DataQualityCheck library across current ingestion pipelines. Establish an active baseline of table staleness metrics and pipeline failures.
**Quick Wins**: Identify and unblock minor technical friction points (e.g., standardizing data serialization, optimizing slow JSONL reads via native pandas operations) to build team trust. Deliver low-hanging fruits for stakeholders to gain trust.

## Days 31–60: Engineering a resilient data lifecycle to eliminate technical debt and guarantee reliability.
**Process Rigor**: Implement structured code review workflows (PR checklists addressing in-place mutations, modular writing components, and robust logging frameworks to phase out standard print statements).
**CI/CD & Observability**: Integrate automated data quality validation steps directly into the CI/CD deployment gates. Introduce centralized log aggregation and alerting patterns to capture data anomalies early.
**Stakeholder Alignment**: Sync with downstream product, business, and compliance teams to refine data latency SLA/SLO expectations and translate those into strict threshold configurations within our validation libraries.

## Days 61–90: Evolving from a reactive engineering model to a high-velocity, self-healing platform.
**Platform Scale**: Transition pipeline processing from fragile, locally typed file loaders/manual process to highly scalable cloud data stores or managed modern data lakehouses.
**Predictive Maintenance**: Evolve data quality metrics from reactive failure alerts to proactive anomaly detection (e.g., dynamic freshness baselines based on business transaction patterns).
**Team Autonomy**: Establish a sustainable on-call rotation framework and documentation culture, enabling the team to operate with high velocity and minimal oversight. 

# GenAI Usage, Guardrails, & Risk Management 
**Internal AI Gateway**: Standardize all development on enterprise-managed GenAI tools (e.g., corporate GitHub Copilot or secure private enterprise LLM endpoints).
**Banned Platforms**: Strictly prohibit the use of unvetted, public-facing, consumer-grade AI models for any development or data engineering tasks.
**Maker-Checker model**: No single individual should have the power to deploy critical system change or pipeline
**Zero Code Injection**: No AI-generated code or configuration can be merged into production without peer code review and passing automated test suites.
**Data Privacy Walls**: Absolute ban on pasting real, obfuscated, or production-adjacent financial/loan data, PII, or internal system architecture keys into GenAI prompts.

