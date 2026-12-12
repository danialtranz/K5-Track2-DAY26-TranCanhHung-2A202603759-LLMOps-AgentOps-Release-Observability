# Báo cáo cá nhân · Day26 Release gate — TranCanhHung-2A202603759

> Mọi nhận định dẫn bằng chứng của chính bạn: digest, metric trong report, dòng audit, trace id / ảnh trong `submission/evidence/`.

## 1. Thông tin

- Họ tên: Trần Cảnh Hưng
- MSSV (trùng `student.yaml`): 2A202603759
- Email: 26ai.hungtc@vinuni.edu.vn
- Link repository: https://github.com/danialtranz/K5-Track2-DAY26-TranCanhHung-2A202603759-LLMOps-AgentOps-Release-Observability
- Dataset version: `ds-f54ca939c6` (main); peak `ds-1bd0fef9c5`
- Hệ điều hành / Python: Windows 10 · Python 3.11.9

## 2. CP1 — Trace agent ADK

- Code TODO 2–7 trong `src/part1_adk_tracing.py` đã hoàn thành. Log: `submission/evidence/cp1-adk-run.log`. Model: `gemini-3.8-flash` (đổi từ mặc định vì 503 high demand).
- Trace CP1 (Langfuse US + export `submission/evidence/cp1-trace-export.json`):
  - Example 1 (tool `say_hello`): trace `186b0c5df7aea1bda8dc7f3c2f1dd5d5` — ảnh `cp1-trace-example1.png`
  - Example 2 (`hello-agent-request`, tags/metadata): trace `a509943e09f87bbfa39198abec2fa8fc`
  - Example 3 (`research-pipeline`): trace `8798069c1c840d9d569cef258eef323a`
  - Example 4 (score `user-feedback`=1 trên `adk-request`): trace **`d14a89286fc09733d09d08dbd1e35d60`**
  - Overview danh sách: `cp1-traces-overview.png`
- Vì sao Example 2 phải dùng `run_async()`: `runner.run()` chạy agent trên worker thread nên OTel context từ `propagate_attributes` không tới span ADK; `run_async()` chạy trong context hiện tại nên tên/tag/metadata vào được trace.

## 3. CP2 — Release unit và baseline

- Digest của v1: `sha256:c21148b181b2c0b4` (`release/registry.json`, report `submission/reports/eval-v1-c21148b1.json`)
- Trường trong digest: `model`, `params`, `prompt`, `tools` (`PINNED_FIELDS`) — quyết định hành vi. Ngoài digest: `name`, `description`, `commit_message` — chỉ mô tả, đổi không được làm “bản khác”.
- Metric baseline v1 (`eval-v1-c21148b1.json`):
  - score **61.7%**; category **85%**; priority **45%**; escalate **55%**
  - json_valid **95%**; tool_error **0%**; p95 **1074 ms**; cost/item **$0.000064**
- Field yếu nhất: **priority (45%)**. Hai ticket minh họa (report `eval-v1-traced.json`):
  - **T003** trace `13470efc75005e0ad91bc7ef0789b61a`: đơn trễ 5 ngày nhưng output `priority: P3`
  - **T012** trace `f72fad89c948b60ffa4f25eaf8ef3161`: hàng hỏng trị giá cao nhưng output `priority: P3`
- Sửa `v1.yaml` sau đăng ký: `eval --label production` / `release` so digest file với registry và **từ chối** nếu lệch — version bất biến; muốn đổi phải tạo bundle mới.

## 4. CP3 — Eval gate

- Lần INCONCLUSIVE: so `eval-v1-c21148b1.json` (n=20) với `eval-v1-limit10.json` (n=10) → **INCONCLUSIVE** vì `candidate n=10 < min_samples=15`. Log: `submission/evidence/gate-inconclusive.log`.
- Lần scratch: `scratch/v1-temp.yaml` (temperature 0.9) → score 51.7% → gate **FAIL** trên `score_drop` (0.10 > 0.02). Log: `submission/evidence/gate-scratch-temp.log`.
- INCONCLUSIVE ≠ FAIL: chưa đủ bằng chứng (mẫu/judge), không kết luận chất lượng → **không được PASS/promote**. FAIL = đủ bằng chứng nhưng check chất lượng hỏng.
- `score_drop` so baseline để bắt “tụt vài điểm nhưng vẫn nhìn ổn tuyệt đối” — regression tương đối so với production hiện tại.

## 5. CP4 — Candidate và phát hành

- `v2.yaml`: thêm luật **P1/P2/P3**, luật **escalate**, **ví dụ**, hạ temperature 0.2→0.15, tăng max_tokens 256→320; giữ `logix-mini`. Nhắm **priority** (và escalate) yếu ở CP2.
- Metric v1 → v2 (từ release `rel-70ebde037e`):

| Metric | v1 | v2 |
|---|---|---|
| score | 61.7% | 86.7% |
| category / priority / escalate | 85% / 45% / 55% | 95% / 85% / 80% |
| p95 latency | 1074 ms | 1139 ms |
| cost / item | $0.000064 | $0.000089 |

- Đánh đổi: p95 ratio ≈ **1.06** (< 1.3); cost ratio ≈ **1.39** (< 2.0) — còn trong policy, đổi prompt/params lấy +25 điểm score.
- Release paused: `rel-d90d308630` (`--judge-timeout 0.3`, coverage 65% → INCONCLUSIVE/paused). Promoted: `rel-70ebde037e`.
- Ảnh check xanh: `submission/evidence/cp4-pr-green.png` — PR https://github.com/danialtranz/K5-Track2-DAY26-TranCanhHung-2A202603759-LLMOps-AgentOps-Release-Observability/pull/1 ; run success https://github.com/danialtranz/K5-Track2-DAY26-TranCanhHung-2A202603759-LLMOps-AgentOps-Release-Observability/actions/runs/48971624093 (`workflow_dispatch` trên `feat/v2-candidate` vì event `pull_request` không tạo run trên repo này).
- So trace v1 vs v2 cùng ticket **T003**: v1 `13470efc75005e0ad91bc7ef0789b61a` (priority sai P3) vs v2 `93b23d6e0972f630617fd6f9a67fedce` (priority đúng). Report: `eval-v1-traced.json`, `eval-v2-traced.json`.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (UTC từ audit):
  - `rel-c5a3f81244` FAIL **blocked** — hotfix v3 không lên production
  - `rel-87cd5b42c4` FAIL **override-promoted** — ticket INC-2601
  - `eval-after-override.json` — production v3: score 91.7% nhưng p95 1996 ms, cost $0.001486
  - `rel-dde3f2267f` **rolled-back** → production v2
- **Thay đổi hotfix** (`diff` v2→v3): chỉ **model** `logix-mini` → `logix-pro`. Log: `submission/evidence/diff-v2-v3.log`.
- **Nguyên nhân gốc**: đổi sang `logix-pro` làm latency/cost tăng mạnh. Gate hỏng: `p95_latency_ratio` **1.75** (> 1.3), `cost_ratio` **16.70** (> 2.0). Trace: **T023** `e99843f5a2dc1334bed2324be719dafb`; **T016** `217ed185011b51d57928271cad5c173a` (`eval-v3-traced.json`).
- **Nếu policy chỉ có ngưỡng tuyệt đối**: lỗi **không bị bắt** — json_valid 95%, tool_error 0%, score **cao hơn** baseline (91.7% > 86.7%). Chỉ check tương đối mới chặn.
- **Override:** `emergency-promotion-v1`, reason *Sales yêu cầu phát hành khẩn tối nay — chấp nhận rủi ro tạm thời*, ticket **INC-2601**. Nên giới hạn quyền, bắt buộc reason+ticket, alert, time-box + rollback plan.
- **Rollback:** `rollback --to-version 2` — đổi nhãn tức thì, không rebuild code.
- **Phòng ngừa:** giữ relative cost/latency; không nâng model tier đắt hơn không qua canary; override có expiry.
- Ảnh check đỏ: `submission/evidence/cp5-pr-red.png` — PR https://github.com/danialtranz/K5-Track2-DAY26-TranCanhHung-2A202603759-LLMOps-AgentOps-Release-Observability/pull/2 ; run failure https://github.com/danialtranz/K5-Track2-DAY26-TranCanhHung-2A202603759-LLMOps-AgentOps-Release-Observability/actions/runs/48972169667

## 7. Bonus

- **B1 — Canary:** `tests/test_my_canary.py` kiểm tra sticky khi tăng %, không re-roll mỗi lượt, abort drain. Hash theo `session_id` chưa đủ nếu mỗi lượt vẫn so `bucket < percent` hiện tại — phải lưu assignment.
- **B2 — Drift:** PSI = **1.0615** → **drift**. Peak eval cùng v2: score 86.7% nhưng category 95%→80%. Đề xuất: `watch` PSI≥0.1, `drift` ≥0.2 + so metric main vs peak.

## 8. Khó khăn và cách xử lý

- Gemini free tier **503 high demand** / model 2.x **404** ở CP1 → đổi `GEMINI_MODEL=gemini-3.8-flash`, chờ cooldown rồi chạy lại; log lỗi ghi trong các lần thử trước khi thành công (`cp1-adk-run.log` là lần pass).
- Event GitHub `pull_request` không tạo workflow run trên repo → dùng `workflow_dispatch` trên nhánh candidate; ảnh `cp4-pr-green.png` / `cp5-pr-red.png` chứng minh PASS/FAIL của `eval-gate`.
- Eval `--limit 10` ghi đè cùng tên report → dùng `--out` tách file (`eval-v1-limit10.json`).
- Export Langfuse `cp1-trace-export.json` kèm ảnh overview/detail để coach đối chiếu khi không mở được project private.

## 9. Tự đánh giá

- **C1 (~9–10/10):** TODO 2–7 xong, CP1 chạy pass, có trace id + ảnh/export Langfuse.
- **C2 (~14–15/10):** digest/tests, baseline, field yếu priority + 2 trace id.
- **C3 (~24–25/10):** gate INCONCLUSIVE + FAIL scratch, giải thích đủ.
- **C4 (~18–20/10):** v2 PASS, paused→promoted, ảnh Actions xanh, metric trước/sau.
- **C5 (~18–20/10):** blocked→override→rollback, ảnh Actions đỏ, phân tích cost/latency.
- **C6 (~8–10/10):** repo/báo cáo đúng tên, evidence + reports đã commit (còn tự nộp LMS).
- **Bonus B1+B2 (~8–10/10):** canary sticky + PSI drift có số liệu.
- Học được nhiều nhất: gate cần **đủ bằng chứng** và so **baseline**; rollback = dời nhãn, không redeploy.

## 10. Tài liệu tham khảo

- CHECKPOINTS.md, RUBRIC.md, SUBMISSION.md, Langfuse Google ADK cookbook
- Công cụ AI: Cursor Agent — implement TODO, chạy CLI, sắp xếp evidence, soạn báo cáo theo số liệu local
