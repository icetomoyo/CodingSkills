# GLOSSARY.md 格式

## 结构

```md
# {上下文名称}

{一两句话描述这个上下文是什么、为什么存在。}

## Language

**Order**:
{一两句话描述这个术语}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment for an **Order**, sent to its **Customer** after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places an **Order**.
_Avoid_: Client, buyer, account
```

## 规则

- **要有主见。** 同一概念有多个词时,选最好的一个,其余列在 `_Avoid_` 下。
- **定义要紧凑。** 最多一两句话。定义它*是*什么,不是它*做*什么。
- **在定义内加粗引用其他术语。** 定义提到词汇表里的另一个术语时,写成 `**Order**`,由所在句子自然交代两者关系。
- **只收录本上下文特有的术语。** 通用编程概念(timeout、error type、utility pattern)不属于,即使项目大量使用。加术语前问:这是本上下文独有的概念,还是通用编程概念?只有前者属于。
- **沿用项目与对话语言。** 词汇表定义跟随项目与当前对话语言撰写(代码类名/标识符按需保留英文),不因模板示例为英文而切换交流语言。
- **出现自然聚类时,用子标题分组。** 若所有术语属于同一连贯领域,平铺即可。

## 单上下文 vs 多上下文

**单上下文(大多数仓库):** 根目录一个 `GLOSSARY.md`。按**限界上下文**而非 package 数量判断——一个 20 个 package 的 monorepo 只要共享同一套语言,仍用单个 `GLOSSARY.md`。

**多上下文:** 当**同一个词在仓库不同部分有不同含义且各自都对**时,再拆成根目录 `GLOSSARY-MAP.md` 列出各上下文、位置及关系:

```md
# Glossary Map

## Contexts

- [Ordering](./src/ordering/GLOSSARY.md) — receives and tracks customer orders
- [Billing](./src/billing/GLOSSARY.md) — generates invoices and processes payments
- [Fulfillment](./src/fulfillment/GLOSSARY.md) — manages warehouse picking and shipping

## Relationships

- **Ordering → Fulfillment**: Ordering emits `OrderPlaced` events; Fulfillment consumes them to start picking
- **Fulfillment → Billing**: Fulfillment emits `ShipmentDispatched` events; Billing consumes them to generate invoices
- **Ordering ↔ Billing**: Shared types for `CustomerId` and `Money`
```

推断结构:

- 有 `GLOSSARY-MAP.md` → 读它找上下文
- 只有根 `GLOSSARY.md` → 单上下文
- 都没有 → 在第一个术语解决时懒创建根 `GLOSSARY.md`

多上下文时,推断当前话题属于哪个上下文。不清楚就问。
