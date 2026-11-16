ORDER:  approve-ka-01
TYPE:   research
TO:     RESEARCHER (5 บอทขนาน)
JOB:    วิธีอนุมัติ Ka Agent ให้ผ่านรีวิว
DONE:   5 รายงานผ่าน critic + 1 เกณฑ์อนุมัติ
FORMAT: รายงานไทย 5 ส่วน + checklist วัดได้
REPORT: ทำ/ได้/ติด/ต่อ 4 บรรทัด
CAP:    ใช้ engine ฟรีเท่านั้น (gemini/groq/cf)

## PROGRAM
STEPS: 1) SEARCHER exa+parallel 5 หัวข้อขนาน 2) TRIM digest 3) WRITER research.py บน host 4) CRITIC gate_text+numbers 5) PLANNER รวมเป็นเกณฑ์อนุมัติเดียว
FILES: orders/approve-ka-01.md, research/approve-ka-*.md, tmp/approve-ka-*
DONE: ทุก run มี critic verdict + cites>=3 + ตัวเลขที่มีใน digest เท่านั้น
ROLLBACK: ลบ research/approve-ka-* ถ้าผลไม่ผ่านเกณฑ์

## 5 หัวข้อวิจัย (ขนาน)
1. human-in-the-loop approval gates for AI agents in production best practices
2. how to evaluate and certify an AI agent before approving deployment benchmark criteria
3. AI agent governance approval checklist audit trail logging enterprise requirements
4. guardrails for AI agents permission allowlist spend caps sandboxing security review
5. how to get executive approval for internal AI agent pilot success metrics ROI evidence
