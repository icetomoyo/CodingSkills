---
name: codebase-design
description: 深模块架构设计共享词汇表与原则。当用户想设计或改进模块接口、寻找加深机会(deepening)、决定 seam 放哪、提升代码可测试性与 AI 可导航性,或其他 skill 需要深模块设计词汇时使用。
---

# Codebase Design(深模块设计)

设计**深模块(deep module)**:把大量行为藏在小接口后面,落在干净的 **seam** 上,直接通过该接口测试。凡涉及代码设计、接口规划或架构重构,统一使用这套词汇与原则——目标是为调用方提供 **leverage**,为维护者提供 **locality**,为所有测试提供干净的测试面。

## 共享词汇

严格使用以下锚词,保持语言一致:

- **Module(模块)**:任何拥有接口与实现的单元,刻意与尺度无关——可以是函数、类、包或跨层垂直切片。_Avoid_: unit、component、service。
- **Interface(接口)**:调用方正确使用该模块所需知道的一切——不仅包含类型签名,还包括不变量、调用顺序约束、错误模式、必需配置与性能特征。_Avoid_: API、signature(过窄,只指类型表面)。
- **Implementation(实现)**:模块内部的代码体。区别于 **Adapter**:某个对象可以是小 adapter 配大 implementation(Postgres 仓储),也可以是大 adapter 配小 implementation(内存假实现)。讨论 seam 槽位时用 **adapter**,其余用 **implementation**。
- **Depth(深度)**:接口处的杠杆率——调用方(或测试)每学习一单位接口所能撬动的行为量。小接口背后藏着大量行为即 **deep**;接口几乎和实现一样复杂即 **shallow**。
- **Seam(接缝,Michael Feathers)**:无需修改某处代码即可改变行为的位置,即模块接口所处的*位置*。把 seam 放在哪是独立的设计决策,区别于 seam 背后放什么。_Avoid_: boundary(与 DDD 的 bounded context 重载)。
- **Adapter(适配器)**:站在某个 seam 上满足其接口的具体实现。描述的是*角色*(填补哪个槽位),而非*内容*(里面装什么)。
- **Leverage(杠杆)**:调用方从深度获得的收益——每学一单位接口换来更多能力,一份实现在 N 处调用和 M 个测试上复利回本。
- **Locality(局部性)**:维护者从深度获得的收益——变更、bug、知识与验证集中在同一处,而非散落各调用方。修一次,处处生效。

## 深 vs 浅

**Deep module** = 小接口 + 厚实现:

```
┌─────────────────────┐
│   Small Interface   │  ← 方法少、参数简
├─────────────────────┤
│                     │
│  Deep Implementation│  ← 复杂逻辑藏在内部
│                     │
└─────────────────────┘
```

**Shallow module** = 宽接口 + 薄实现(直通转发):

```
┌─────────────────────────────────┐
│       Large Interface           │  ← 方法多、参数杂
├─────────────────────────────────┤
│  Thin Implementation            │  ← 几乎只做透传
└─────────────────────────────────┘
```

设计接口时逐项追问:
- 能否减少暴露的方法数?
- 能否简化参数形状与前置约定?
- 能否把更多复杂度与分支藏进实现?

## 核心原则

- **深度是接口的属性,而非实现的属性。** 一个深模块内部可以由多个可替换、可测试的小部件组成,但它们留在内部,不外泄到接口。模块可以同时拥有内部测试用的 **internal seams** 与面向外部的 **external seam**。
- **Deletion test(删除测试)。** 设想删掉这个模块:如果复杂度随之消失,它是无价值的直通层;如果复杂度在 N 个调用方处重新冒出来,它配得上存在。
- **接口即测试面(The interface is the test surface)。** 调用方与测试跨越同一条 seam。当你发现测试必须绕过接口钻进内部时,通常是模块形状错了。
- **单 adapter 是假想 seam,双 adapter 才是真 seam。** 仅当跨越 seam 的东西确实存在变化(典型为生产实现 + 测试替身,或两种真实传输)时才引入 seam。

## 为可测试性设计接口

1. **注入依赖,而非内部硬创建**——把外部协作者作为参数传入(如 `processOrder(order, paymentGateway)`),不把 `new StripeGateway()` 写死在函数体内。
2. **返回结果,而非修改外部状态**——优先纯计算返回新值(如 `calculateDiscount(cart): Discount`),减少隐式副作用。
3. **收敛表面积**——方法越少、参数越简,测试构造越轻。

## 术语关系

- 一个 **Module** 拥有恰好一个 **Interface**(呈现给调用方与测试的表面)。
- **Depth** 是 **Module** 的属性,相对其 **Interface** 衡量。
- **Seam** 是 **Module** 的 **Interface** 所处的位置。
- **Adapter** 落在 **Seam** 上并满足该 **Interface**。
- **Depth** 为调用方带来 **Leverage**,为维护者带来 **Locality**。

## 排除的旧口径

- 不用 Ousterhout 的"实现行数 / 接口行数"比值衡量深度(容易鼓励注水实现);改用**接口杠杆率**。
- 不把 Interface 窄化为 TypeScript `interface` 关键字或类的 public 方法列表。
- 不用 Boundary 指代 seam(保留给 DDD 限界上下文)。

## 深入参考(按需读取)

- **按依赖类型加深一组浅模块**:读 [DEEPENING.md](DEEPENING.md)——四类依赖分类、seam 纪律与"替换而非叠加"测试策略。
- **并行探索多套截然不同的接口方案**:读 [DESIGN-IT-TWICE.md](DESIGN-IT-TWICE.md)——派 3+ 独立全新上下文子代理从不同极端约束设计接口并对比推荐。

## 与其他 skill 的关系

- `improve-codebase-architecture`:扫描存量代码库寻找加深机会时调用本 skill 取统一词汇与 `DESIGN-IT-TWICE.md`。
- `to-spec`:规划模块接口与前置 seam 时,可调用本 skill 校验接口深度。
- `tdd`:测试聚焦于 pre-agreed seams,与本 skill 的"接口即测试面"同源。

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills) — codebase-design skill.
