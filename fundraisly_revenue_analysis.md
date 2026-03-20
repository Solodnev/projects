# Fundraisly — Revenue Estimation Analysis

**Дата анализа:** 2026-03-20
**Аналитик:** AI Revenue Analyst (Venture/PE level)
**Компания:** Fundraisly (https://fundraisly.com/)
**Основатель:** Dave Waiser (ex-CEO Gett, raised $1B+)

---

## 1. Краткий вывод

Fundraisly — это **сервисный/агентский бизнес** (НЕ SaaS) по организации встреч с инвесторами для стартап-фаундеров (Seed+). Бизнес-модель с низкой масштабируемостью, завязанная на ручной работе и нетворк основателя. Оценочный **MRR: $50K–$200K**, **ARR: $600K–$2.4M**.

---

## 2. Диапазон MRR / ARR

| Сценарий | MRR | ARR |
|---|---|---|
| **Conservative** (нижняя оценка) | $50K | $600K |
| **Base case** (наиболее вероятный) | $120K | $1.4M |
| **Optimistic** (верхняя оценка) | $200K | $2.4M |

---

## 3. Ключевые драйверы выручки

### Собранные сигналы (evidence)

| Сигнал | Источник | Значение |
|---|---|---|
| Бизнес-модель | Сайт | Guided fundraising — бронирование встреч с инвесторами для фаундеров |
| Целевой сегмент | Сайт | Seed+ стартапы (НЕ pre-seed) |
| Обещание | Сайт | 20–40 investor meetings за 90 дней |
| Track record | Сайт | 200+ successful fundraising campaigns (lifetime) |
| Размер команды | RocketReach (7 email-форматов), косвенные данные | ~5–10 человек (ASSUMPTION) |
| Ценообразование | НЕ публичное | Нет данных; оценка по рынку |
| Testimonial #1 | Сайт | 49 pitches за 2 месяца (ожидали ~10/мес) |
| Testimonial #2 | Сайт | ~100 investor calls за 2 месяца |
| Testimonial #3 | Сайт | 110 connections, 16 calls за первые 3 дня |
| Основатель | Публичные источники | Dave Waiser, ex-CEO Gett ($1.1B valuation), raised $1B+ |
| Сестринская компания | CaltechTech/Crunchbase | Accumulator — raised $46M at $140M valuation (отдельный бизнес) |

### Индустриальные бенчмарки для аналогичных сервисов

- Retainer: $5K–$15K/мес
- Success fee: 3–6% от привлечённого раунда
- Типичный Seed/Series A раунд: $2M–$10M
- Типичная success fee при $5M раунде: $150K–$300K (при 3–6%)

---

## 4. Модели расчёта

### Модель 1: Bottom-Up (цена × клиенты)

**Assumptions (помечены):**
- **ASSUMPTION:** Ценообразование — retainer $5K–$10K/мес + success fee 3–5%
- **ASSUMPTION:** Средняя длительность engagement: 3 месяца
- **ASSUMPTION:** Одновременно обслуживается 8–15 клиентов (ограничение capacity маленькой команды)
- **ASSUMPTION:** ~50–70 новых клиентов в год (200+ campaigns за ~3–4 года существования)

**Расчёт retainer-компоненты:**
- Conservative: 8 клиентов × $5K/мес = **$40K MRR**
- Base: 12 клиентов × $7.5K/мес = **$90K MRR**
- Optimistic: 15 клиентов × $10K/мес = **$150K MRR**

**Расчёт success fee компоненты (amortized monthly):**
- **ASSUMPTION:** ~40–60 успешных кампаний в год
- **ASSUMPTION:** Средний раунд $4M, success fee 4%
- Conservative: 40 deals × $4M × 3% / 12 = **$40K/мес**
- Base: 50 deals × $4M × 4% / 12 = **$67K/мес**
- Optimistic: 60 deals × $5M × 4% / 12 = **$100K/мес**

**ОДНАКО:** Success fee — lumpy revenue (приходит разом при закрытии раунда), не recurring. Для MRR корректнее считать только retainer.

**Итого Модель 1 (только retainer = recurring):**
- Conservative MRR: **$40K**
- Base MRR: **$90K**
- Optimistic MRR: **$150K**

**Итого Модель 1 (retainer + amortized success fees = total revenue):**
- Conservative: **$80K/мес → $960K/год**
- Base: **$157K/мес → $1.9M/год**
- Optimistic: **$250K/мес → $3.0M/год**

---

### Модель 2: Unit Economics (цена за meeting × объём)

**Assumptions:**
- **ASSUMPTION:** Fundraisly в среднем организует 30 meetings per client (среднее между 20 и 40)
- **ASSUMPTION:** Цена за организованную встречу с инвестором: $150–$300 (рыночный бенчмарк для lead gen в B2B)
- **ASSUMPTION:** 12 активных клиентов одновременно

**Расчёт:**
- Meetings в месяц на клиента: ~10 (30 за 3 месяца)
- Total meetings в месяц: 12 × 10 = 120 meetings
- Conservative: 120 × $150 = **$18K/мес** (слишком мало — эта модель не учитывает premium positioning)
- Base: 120 × $500 = **$60K/мес** (с учётом premium за нетворк)
- Optimistic: 120 × $1,000 = **$120K/мес** (включая success component)

> **Вывод:** Модель per-meeting недооценивает выручку, т.к. ценность Fundraisly не в количестве meetings, а в качестве (a16z, tier-1 VCs) и в полном сопровождении процесса.

---

### Модель 3: Top-Down (через размер команды и capacity)

**Assumptions:**
- **ASSUMPTION:** Команда ~7 человек (на основе RocketReach data)
- **ASSUMPTION:** 4–5 человек занимаются клиентской работой (остальные — ops, marketing, founder)
- **ASSUMPTION:** Каждый account manager ведёт 2–4 клиента одновременно
- **ASSUMPTION:** Revenue per employee в advisory/consulting: $150K–$300K/год

**Расчёт:**
- Conservative: 7 × $150K = **$1.05M/год → $87K MRR**
- Base: 7 × $200K = **$1.4M/год → $117K MRR**
- Optimistic: 7 × $300K = **$2.1M/год → $175K MRR**

**Sanity check:** Revenue per employee $200K — реалистично для небольшого advisory бизнеса с premium positioning.

---

## 5. Консолидированная оценка

Усреднив три модели:

| Метрика | Conservative | Base Case | Optimistic |
|---|---|---|---|
| **MRR (recurring only)** | $40K–$50K | $90K–$120K | $150K–$200K |
| **ARR (recurring only)** | $480K–$600K | $1.1M–$1.4M | $1.8M–$2.4M |
| **Total Revenue (вкл. success fees)** | $960K/год | $1.9M/год | $3.0M/год |
| **Active Clients** | ~8 | ~12 | ~15 |
| **Team Size** | ~5–7 | ~7–8 | ~8–10 |

---

## 6. Риски и неопределённости

### Высокие риски:
1. **Нет публичного pricing** — все ценовые assumptions основаны на индустриальных бенчмарках. Реальная цена может отличаться в 2x в любую сторону.
2. **"200+ campaigns" — lifetime, не annual.** Если бизнесу 4+ года, это ~50/год. Если 2 года — ~100/год. Существенно влияет на модель.
3. **Success fees — lumpy revenue.** Большая часть выручки может приходить в отдельные месяцы, создавая волатильность.
4. **Зависимость от основателя.** Dave Waiser — ключевой актив (нетворк, репутация). Key-man risk максимальный.

### Средние риски:
5. **Маркетинговые claims могут быть завышены.** "200+ successful campaigns" — нет определения "successful" (закрытый раунд? или просто проведённые meetings?).
6. **Команда может быть shared с Accumulator.** Если часть команды работает на оба проекта, effective capacity Fundraisly ниже.
7. **Отсутствие в review-платформах** (G2, Capterra, Trustpilot) — либо слишком нишевый, либо слишком маленький бизнес.

### Ограничения роста:
8. **Агентский бизнес = линейное масштабирование.** Каждый новый клиент требует человеко-часов. Нет software leverage.
9. **TAM ограничен.** Seed+ фаундеры, готовые платить premium за fundraising advisory — узкая ниша.
10. **Macro-зависимость.** В условиях downturn (меньше раундов) спрос на услугу падает, и success fees сокращаются.

---

## 7. Confidence Level

**СРЕДНИЙ (Medium)**

**Обоснование:**
- (+) Чётко понятна бизнес-модель
- (+) Индустриальные бенчмарки pricing хорошо изучены
- (+) Есть количественные сигналы (200+ campaigns, testimonials с конкретными числами)
- (−) Нет публичного pricing — ключевой input модели основан на assumptions
- (−) Размер команды — косвенная оценка
- (−) Невозможно отделить success fees от retainer без инсайдерских данных
- (−) Нет независимых review / подтверждений

---

## 8. Инвестиционная перспектива

> **"Купил бы я этот бизнес по этим метрикам?"**

### Плюсы:
- Сильный founder с proven track record (Gett — $1.1B valuation)
- Premium positioning в нише с готовностью платить (фаундеры в fundraising mode)
- Network effects: чем больше deals → тем больше investor connections → тем лучше results

### Минусы:
- **Не масштабируется как software.** Это consulting/agency бизнес с линейной зависимостью revenue от headcount.
- **Key-man risk** — Dave Waiser = бизнес. Без него ценность резко падает.
- **Нет moat.** Другие сервисы (Spectup, OpenVC, placement agents) предлагают похожее.
- **Cyclicality.** Fundraising market зависит от макро — в downturn бизнес может сократиться на 30–50%.

### Вердикт:
При оценке $1.4M ARR (base case) и мультипликаторе 3–5x для advisory бизнеса, **fair value = $4M–$7M**. Однако стратегическая ценность нетворка Dave Waiser и бренда Gett может оправдать premium до $10M–$15M для стратегического покупателя.

---

## Источники

- [Fundraisly.com](https://fundraisly.com/)
- [Dave Waiser — LinkedIn](https://www.linkedin.com/in/shaharwaiser/)
- [Accumulator — $46M raise — CalcalisTech](https://www.calcalistech.com/ctechnews/article/hjyqghaqjg)
- [Dave Waiser — TechAviv](https://www.techaviv.com/people/dave-waiser)
- [Gett — Dave Waiser departure](https://www.gett.com/blog/after-a-new-record-quarter-founder-dave-waiser-departs-for-a-new-venture-current-execs-krasnykh-and-de-renzi-appointed-co-ceos/)
- [Fundraising Consultant Fees — Industry Benchmarks](https://freestartupfunding.com/costs/fundraising-consultant)
- [Capital Raising Fees — Forecastr](https://www.forecastr.co/blog/capital-raising-fees)
- [Spectup — Investor Outreach Service](https://www.spectup.com/investor-outreach-service)
- [Fundraisly — RocketReach](https://rocketreach.co/fundraisly-email-format_b698f0d2c8af778f)
