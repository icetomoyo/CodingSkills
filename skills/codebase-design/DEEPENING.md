# Deepening(加深浅模块集群)

基于 [SKILL.md](SKILL.md) 的共享词汇(**module**、**interface**、**seam**、**adapter**),说明面对不同依赖类型时如何安全地把一组浅模块加深为一个深模块。

## 四类依赖与测试落点

评估加深候选时,先给它的依赖分类——依赖类别决定了加深后跨 seam 的测试方式。

### 1. 进程内(In-process)

纯计算、内存状态、无 I/O。始终可加深:合并浅模块集群,直接通过新接口测试,无需 adapter。

### 2. 本地可替身(Local-substitutable)

在测试套件里拥有真实本地替身的依赖(如 PGLite 替 Postgres、内存文件系统)。只要替身可用即可加深:测试套件直接连本地替身跑新接口。seam 留在内部,不在模块外部接口暴露额外 port。

### 3. 远程自有服务(Remote but owned — Ports & Adapters)

跨网络边界的自有服务(微服务、内部 API)。在 seam 处定义一个 **port(接口)**,深模块持有业务逻辑,传输层作为 **adapter** 注入——生产注入 HTTP/gRPC/队列 adapter,测试注入内存 adapter。

典型建议表述:*"在 seam 处定义 port,生产注入 HTTP adapter、测试注入内存 adapter,让核心逻辑收束进一个深模块。"*

### 4. 外部第三方(True external — Mock)

不受己方控制的第三方服务(Stripe、Twilio 等)。深模块通过注入 port 接收外部依赖,测试提供 mock adapter。

## Seam 纪律

- **单 adapter 是假想 seam,双 adapter 才是真 seam。** 仅当至少存在两个合理 adapter(通常为生产 + 测试)时才引入 port;只有一个 adapter 的 seam 只是徒增间接层。
- **区分 internal seams 与 external seam。** 深模块内部可以保留供内部组件使用的 internal seams,但外部接口只暴露调用方真正需要的表面,不因内部测试而外泄。

## 测试策略:替换而非叠加(Replace, don't layer)

- 针对加深后的新模块接口编写行为测试,**接口即测试面**。
- 新接口测试就位后,**删除**原本绑在旧浅模块上的碎单测,避免双层冗余拖慢重构。
- 测试只断言通过接口可观测的结果,不探测内部状态;内部实现重写而外部行为不变时,测试应全部存活。
