# FIRE LIST — ปลด engine ที่ไม่คุ้ม (15 พ.ย. 2026)

ฐานข้อมูล: `growth/ledger.jsonl` 20 งานจริง + ผลทดสอบ engine 14 พ.ย. (Level3 / agentic-long / cap tests)

## ปลดทันที (ห้ามใช้เป็นตัวหลักหรือตัวสำรองใน chain)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| openrouter | rework ทั้ง 4 งาน · content ว่างจาก rate-limit · report เพี้ยน 3 ครั้ง | groq |
| zai glm-4.7 | คืนว่างทุกครั้ง 0/14 เทสต์ | glm-4.5-flash (ถ้าจำเป็น) |
| gem (Gemma 4 31B) | 429 จากต้นทาง ทุกครั้งที่ทดสอบ | groq |
| dsh (เป็น worker หลัก) | 23.7s/รอบ เทียบ groq 2.0s (ช้ากว่า ~12 เท่า) ผล 3/3 เท่ากัน | groq |

## ปลดเพิ่ม (15 พ.ย. 2026 · DEEP-RESEARCH trial)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **Jina DeepSearch** | 115.5s/query (เกินเกณฑ์ 92.5%) · 171,502 tokens/query (~58 ครั้งจาก 10M) · license **CC-BY-NC = ห้ามใช้เชิงพาณิชย์** | Exa deep (3.4–15.8s, 10 แหล่ง) |

## ปลดเพิ่ม (15 พ.ย. 2026 · ชั้นค้นเว็บ)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **Bright Data** | บัญชีไม่มี zone เลย (`/zone/get_active_zones` → `[]`) เรียก SERP ไม่ได้ทุกทาง | Serper (0.8s) / Firecrawl (1.8s) |

## ปลดเพิ่ม (15 พ.ย. 2026 · self-host)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **GPT Researcher (self-host)** | ติดตั้งผ่านแต่รันไม่จบ: langchain-google-genai 4.5.0 คืน content เป็น list → `choose_agent` ล้ม `TypeError` · ต้องดูแล venv/โมเดลเอง เกินคุ้ม | Exa deep (3.4–15.8s) |

## ปลดเพิ่ม (15 พ.ย. 2026 · ผลทดสอบรอบ 3)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **Parallel** | 101s/query (เกิน 60s 68%) · แหล่ง 3 เท่านั้น | You.com (12.6s, 6.7 แหล่ง) |
| **Valyu** | 156.8s/query (เกิน 161%) แม้ได้ 61 แหล่ง | Exa (3.4-15.8s) — แลกความเร็วกับความลึก |
| **Zhipu GLM** | คีย์ 401 "token expired or incorrect" ทั้ง api.z.ai และ open.bigmodel.cn | You.com |
| **Mistral Agents** | ต้องจ่ายเงิน (ผิดกติกาข้อ 3) | You.com |

## ปลดเพิ่ม (15 พ.ย. 2026 · ตัดความเสี่ยงเรื่องเงิน)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **Linkup** | 25-31s (ช้ากว่า MCP ~30 เท่า) · โควตาฟรี 4,000 ครั้งเดียว แล้ว $0.25-2.50/request | Parallel MCP (0.86s, 10 แหล่ง) |
| **You.com** | 10-16s · 100 search/วัน · credit $100 หมดใน 60 วัน แล้ว $12-1,200/1k | Exa MCP / Exa deep-lite |

## ปลดเพิ่ม (15 พ.ย. 2026 · Firecrawl /agent)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **Firecrawl /agent** | async ค้างที่ 40s+ ยังไม่เสร็จในรอบทดสอบ (เกินเกณฑ์ 60s หรือใกล้เต็ม) · ฟรีแค่ 5 ครั้ง/วัน | Parallel MCP (0.86s) |

## ปลดเพิ่ม (15 พ.ย. 2026 · รอบ 5)
| engine | หลักฐาน | แทนด้วย |
|---|---|---|
| **DeepAPI (ทั้งเจ้า · FIRE ถาวร)** | 402 insufficient_credits: ต้องใช้ $1.875/query (Exa deep-reasoning $0.015 = แพงกว่า ~125 เท่า) | Exa deep-reasoning / Parallel MCP |
| ~~DeepAPI search/web~~ | ทำงานได้ 1.05s/10 ผล แต่คิด $0.012/query ขณะที่ MCP ฟรีให้ 10 ผลใน 0.86s | Parallel MCP (ฟรี) |
| **NewsCatcher / CatchAll (FIRE ถาวร)** | v3-api ตอบ 401 "invalid API key" (คีย์ใช้ไม่ได้) + เป็นข่าว ไม่ใช่ deep research | — |

## ลดบทบาท (ใช้เฉพาะเงื่อนไขแคบ)
| engine | เก็บไว้ทำอะไร | เงื่อนไข |
|---|---|---|
| cf | ร่าง impl-spec / ข้อความทั่วไป | ห้าม JSON, ห้ามกฎซ้อน (เทสต์ 43%) |
| cer | งานสั้น/JSON เร็ว | ห้ามงาน bulk (RPM ตก) |
| dsh | กฎซ้อนเกิน 4 ข้อ | ไม่ใช้เป็นค่าเริ่มต้น |

## เก็บเป็นตัวหลัก
| engine | บทบาท | หลักฐาน |
|---|---|---|
| groq | **default ทุกงานปกติ** | 2.0s/รอบ · Level3 3/3 · agentic 6/6 |
| gemini | เขียนรายงานวิจัย | 16,806 chars / 7 แหล่ง / rework 0% (โควตา 20 req/วัน) |
| deepseek-flash | PLANNER / เขียน ORDER / ประตู gate | งาน planner ล่าสุดผ่าน |
| dsh-pro | คิดยาก/ยาวเท่านั้น | Depth 84% แต่เป็นตัวจ่ายเงิน |

## ทำไมตัดแบบนี้
- ตัวชี้วัดที่ใช้: rework% จาก ledger, เทสต์ผ่าน, เวลาต่อรอบ — ไม่ใช่ความรู้สึก
- งานปกติของทีมคือ "เขียน/ตรวจ/สรุปสั้น" → groq เร็ว 2.0s และผ่านเทสต์เต็ม จึงเป็นค่าเริ่มต้น
- ตัวที่ช้า 12 เท่าแต่ผลเท่ากัน = ต้นทุนเวลาเปล่า; ตัวที่ rework ทุกงาน = ต้นทุนแก้ฟรี
