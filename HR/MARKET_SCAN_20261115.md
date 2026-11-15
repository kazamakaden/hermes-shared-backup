# MARKET SCAN — Deep Research providers ทั้งตลาด (15 พ.ย. 2026)
**กติกา 3 ข้อ (ใช้ตัดสินทุกราย):** 1) ต้องดีขึ้นไม่ฉุดลง 2) ต้องเร็ว ≤60s 3) ต้องถูก/ฟรีจริง

## กลุ่มที่วัดจริงแล้ว (สรุป)
| ผู้ให้บริการ | เวลา | แหล่ง | ต้นทุน | สถานะ |
|---|---|---|---|---|
| Exa deep | 3.4-15.8s | 10 | $0.012/query (ฟรี $10/เดือน ≈ 833) | **จ้าง (หลัก)** |
| Tavily search | 0.2-0.3s | 6 | 1,000 credits/เดือน | จ้าง (คำตอบสั้น) |
| Linkup search deep | 24.9-30.8s | 9-12 | 4,000 query ฟรี | จ้าง (สำรอง) |
| Serper search | 0.8s | 6 | 2,500 query (ครั้งเดียว) | จ้าง (ชั้นค้น) |
| Firecrawl search | 1.8s | 6 | 1,000 credits/เดือน | จ้าง (ชั้นค้น) |
| Parallel base | 101s | 3 | $5 credit/เดือน (ต้องบัตร) | สำรองท้าย |
| Valyu fast | 156.8s | 61 | 2,000 credits/เดือน ≈ 80 งาน | slow lane |
| Jina DeepSearch | 115.5s | 105 | 10M tokens ≈ 58 ครั้ง · CC-BY-NC | ปลด |
| Bright Data | — | — | 5,000 credits/เดือน แต่ไม่มี zone | ปลด |
| GPT Researcher self-host | ล้ม | — | ฟรี | ปลด |
| Gemini Deep Research API | — | — | ไม่มีฟรี (429 limit 0) | ไม่รับ |
| OpenAI o3-deep-research | — | — | $10/$40 ต่อ M token | ไม่รับ |
| Perplexity Agent API | — | — | ไม่มีฟรี (per token) | ไม่รับ |
| xAI Grok DeepSearch | — | — | ไม่มีฟรีบน API | ไม่รับ |

## ผู้สมัครใหม่ที่ยังไม่ได้ทดสอบ (endpoint มีจริง)
| ผู้ให้บริการ | endpoint | โควตาฟรี | ต้องมีคีย์ | หมายเหตุ |
|---|---|---|---|---|
| **Mistral Agents API** (websearch tool) | `api.mistral.ai/v1/agents/completions` → 401 | มี free tier บน La Plateforme | ใช่ | น่าทดสอบเป็นอันดับแรก เพราะรองรับ websearch ในตัว agent |
| **Zhipu GLM** (web search) | `open.bigmodel.cn/api/paas/v4/chat/completions` → 401 | 1M tokens แรกฟรี · GLM-4.7-Flash ฟรี | ใช่ | มี web search built-in |
| **You.com Research** | `api.you.com/v1/research` → 401 | 100 search/วัน (keyless MCP) + $100 credit 60 วัน | ใช่ | Research API คิด $12-1,200 ต่อ 1k ตาม effort |
| Brave Search (ชั้นค้น) | 422 (ต้อง key) | $20/เดือน ≈ 2,000 query | มีคีย์ใน .env แล้ว | ใช้เป็นชั้นค้นของเราได้ |
| Google CSE (ชั้นค้น) | 403 | 100 query/วัน | ใช่ | สำรองชั้นค้น |

## คำตัดสินตลาด ณ วันนี้
- **deep research ที่ฟรีจริงและเร็ว ≤60s ตอนนี้มีตัวเดียว: Exa** (ที่เหลือช้ากว่า 60s ทั้งหมด)
- ที่ยังเหลือให้ล่าคีย์ฟรี: **Mistral · Zhipu GLM · You.com** (ทั้งสามเป็น managed API ไม่ต้องดูแล venv)
- ยังไม่พบผู้ให้บริการ deep research ฟรีรายใหม่ที่วัดได้ ≤60s + ≥3 แหล่ง ในกลุ่มที่เหลือ — ถ้าหมดสามตัวนี้ = ตลาดฟรีหมดจริง

## ขั้นถัดไป
1. ขอคีย์ฟรี 3 ตัว (Mistral, Zhipu, You.com) แล้วรัน `bin/deep_research.py --provider <p> --bench` เทียบเกณฑ์เดิม
2. ใครผ่าน ≤60s + ≥3 แหล่ง → ขึ้นแทน Exa หรือเป็นสำรอง
3. ใครตก → เข้า FIRE LIST พร้อมเหตุผลแบบเดียวกับ Jina/Bright Data/GPT Researcher
