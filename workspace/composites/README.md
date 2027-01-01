# Composites

Reserved for **shared** process-bigraph composites reused across studies (declared in
`workspace.yaml` under `layout.composites`).

Currently empty: each study so far defines its baseline composite inline in its
`study.yaml` (`composite: viva_autopoiesis.<module>.initial`). When a composite is shared
by two or more studies — likely from **S3 (driving)** onward, where a driven-production
core will be reused by S4–S7 — factor it out here.
