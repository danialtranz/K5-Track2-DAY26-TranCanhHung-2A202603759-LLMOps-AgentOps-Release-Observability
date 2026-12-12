# Evidence

Ảnh và log bằng chứng. Report JSON do CLI sinh ra nằm ở `submission/reports/` — không sửa tay.
Không commit `.env` hoặc ảnh lộ secret key.

## Ảnh (đúng tên nộp)

```text
cp4-pr-green.png              # GitHub Actions eval-gate SUCCESS (v2)
cp5-pr-red.png                # GitHub Actions eval-gate FAILURE (v3-hotfix)
cp1-trace-example1.png        # Langfuse: hello_agent + tool say_hello (cây span)
cp1-traces-overview.png       # Langfuse: danh sách trace CP1 + triage
cp1-trace-export.json         # Export Langfuse (gồm adk-request / hello-agent-request / research-pipeline)
```

## Log CLI

```text
cp1-adk-run.log
gate-inconclusive.log      gate-scratch-temp.log
ci-v2.log                  ci-v3-hotfix.log
release-v2-paused.log      release-v2-promoted.log
make-fault.log             diff-v2-v3.log
release-v3-blocked.log     release-v3-override.log
eval-after-override.log    rollback-v2.log
drift.log                  eval-peak.log
eval-v2-traced.log
```
