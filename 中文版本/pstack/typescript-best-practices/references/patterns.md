# TypeScript 模式

`SKILL.md` 中每条规则的代码示例。其背后的原则与具体语言无关。参见 **type-system-discipline** 和 **boundary-discipline** 原则 skill。

## 品牌类型（Branded types）

为原始类型打上品牌标签，防止相互混用。在边界处校验一次，下游代码直接信任该类型。

```ts
type AgentId = string & { readonly __brand: "AgentId" };

function isAgentId(input: string): input is AgentId {
  return isUUID(input);
}

function parseAgentId(input: string): AgentId {
  if (!isAgentId(input)) throw new Error(`Invalid agent id: ${input}`);
  return input;
}

function focusAgent(id: AgentId): void {
  /* 输入已受信任 */
}
```

统一采用 `readonly __brand: 'X'` 这种写法，不要另起炉灶发明新约定。

## 可辨识联合（Discriminated unions）

用字面量判别字段为变体建模。每个变体共享同一个字段名，且各自的值唯一，因此不可能的组合无法被表示。

```ts
// 不要这样。布尔值加可选字段会让矛盾状态得以存在。
type DiffState = { loading: boolean; diff?: GitDiff; error?: string };

// 应该这样。只存在合法状态。
type DiffState =
  | { kind: "loading" }
  | { kind: "ready"; diff: GitDiff }
  | { kind: "error"; error: string };
```

选定一个判别字段名（`kind`、`type`、`tag`）并始终坚持使用。

## 构造式建模（Constructive modeling）

用全部合法的部件搭出类型，而不是用宽松类型配合运行时检查去限制。

非空数组，使用可变元组：

```ts
type NonEmpty<T> = [T, ...T[]];

// 不要这样：T[] 加长度检查，每个调用方都得重复一遍
function pickWinner(entries: string[]): string {
  if (entries.length === 0) throw new Error("no entries");
  return entries[Math.floor(Math.random() * entries.length)];
}

// 应该这样：该类型的空值根本无法存在
function pickWinner(entries: NonEmpty<string>): string {
  return entries[Math.floor(Math.random() * entries.length)];
}
```

在普通 `T[]` 传入的地方，用守卫收窄一次，这个事实就会顺着类型传递下去：

```ts
const isNonEmpty = <T>(arr: T[]): arr is NonEmpty<T> => arr.length > 0;
```

偶数长度，用二元组数组：

```ts
type Pairs<T> = [T, T][];
```

时间范围，用起点加持续时间：

```ts
// 不要这样：靠注释维持不变量
type TimeRange = { start: Date; end: Date }; // start <= end

// 应该这样：负区间根本写不出来；需要时再推导结束时间
type TimeRange = { start: Date; durationMs: number };
```

让 `durationMs` 保持为普通数字。只有当原始数字有可能被误传到需要持续时间的地方时，才按“品牌类型”一节为其打品牌，不要条件反射式地乱加。选择能让错误状态无法构造的表示形式，再在其上暴露所需的读取方式（如 `pairs.flat()`、`rangeEnd()` 辅助函数）。

## 最简全函数类型（Simplest total type）

不要把所有类型都一味收紧。当对 `T[]` 的所有操作都是全函数时，保留 `T[]`：

```ts
const sum = (xs: number[]) => xs.reduce((a, b) => a + b, 0); // [] 的和是 0，没问题
```

只有当宽松类型迫使调用处撒谎时才收紧。典型破绽包括 `!`、`arr[0] as T` 以及“绝不应该发生”的异常抛出：

```ts
// 不要这样：把偏函数风险偷渡过编译器
function newestSession(sessions: Session[]): Session {
  return sessions.at(0)!;
}

// 应该这样：收紧输入类型，断言随之消失
function newestSession(sessions: NonEmpty<Session>): Session {
  return sessions[0];
}
```

另一种全函数签名是将返回值放宽为 `Session | undefined`。

## 用 `unknown` 代替 `any`

外部数据一律是 `unknown`，使用前先收窄。

```ts
// 不要这样
function handle(input: any) {
  return input.foo.bar;
}

// 应该这样
function handle(input: unknown) {
  if (typeof input === "object" && input !== null && "foo" in input) {
    // 已收窄；编译器会校验属性访问
  }
}
```

外部数据来源包括 RPC 载荷、`JSON.parse`、`postMessage`、IPC、文件内容、环境变量、数据库查询结果。

## Schema 优先于手写守卫

在为外部数据编写逐属性检查的类型守卫之前，先查看仓库里已有的运行时 schema 库和现有 schema。让一份 schema 统一负责校验，并从中推导 TypeScript 类型。不要同时维护一份 schema、一个重复的 interface 和一个可能彼此漂移的守卫。

```ts
import { z } from "zod";

const UserSchema = z.object({
  id: z.string().uuid(),
  role: z.enum(["admin", "member"]),
});

type User = z.infer<typeof UserSchema>;

function parseUser(input: unknown): User {
  return UserSchema.parse(input);
}
```

当失败属于预期分支时，使用 `safeParse`。若仓库使用其他 schema 库，则使用其等价的类型推导辅助工具。不要仅仅为了一个守卫而引入新的 schema 依赖。这条规则优先复用代码库已经信任的 schema 体系。

## 禁止 `as` 强制转换

每一个 `as` 都是潜在的运行时崩溃。只有在类型系统已经验证了该断言之后才能转换。

```ts
import { z } from "zod";

// 不要这样
const user = data as User;

// 不要这样
function isUser(data: unknown): data is User {
  return typeof data === "object" && data !== null && "id" in data;
}

// 应该这样
const userSchema = z.object({ id: z.string(), name: z.string() });
type User = z.infer<typeof userSchema>;

function parseUser(data: unknown): User {
  return userSchema.parse(data);
}
```

当类型先于校验器存在时，把校验器标注为它所证明的类型。这样编译器就会拒绝证明力度不足的校验器。把下面对象中的 `name` 删掉，赋值就会编译失败。

```ts
type User = { id: string; name: string };

const userSchema: z.ZodType<User> = z.object({ id: z.string(), name: z.string() });
```

从现有代码中重构去掉 `as` 时，先查明 TypeScript 为什么无法推导：

- 缺少判别字段：补一个判别字段，改用可辨识联合。
- 来源类型过宽（例如 `Record<string, unknown>`）：将其收窄。
- 未类型化的边界：用拥有该结构的 schema 解析。仅在确实没有 schema 时再新增。
- 确实无法用类型系统直接表达：使用品牌类型或 `satisfies`。

## 类型收窄优先级

从最佳到兜底手段依次为：

1. **可辨识联合 switch / if。** 编译器会自动收窄。
2. **`in` 运算符。** `"key" in obj` 会收窄到包含该键的变体。
3. **`typeof` / `instanceof`。** 用于原始类型和类实例。
4. **用户自定义类型守卫。** 当以上方式不够用时使用。
5. **`as` 强制转换。** 仅在校验之后使用。

```ts
function area(s: Shape): number {
  if ("radius" in s) return Math.PI * s.radius ** 2; // 收窄为 circle
  return s.width * s.height; // 收窄为 rect
}
```

## 类型守卫

守卫必须真正校验所声称的条件。一个说谎的守卫比 `as` 更糟糕。

```ts
function isCircle(s: Shape): s is Shape & { kind: "circle" } {
  return s.kind === "circle";
}
```

尽量优先使用判别字段收窄。

## 穷尽性检查

在默认分支中，将判别值赋给一个 `never` 类型的局部变量。

```ts
// 返回值的 switch
function area(s: Shape): number {
  switch (s.kind) {
    case "circle":
      return Math.PI * s.radius ** 2;
    case "rect":
      return s.width * s.height;
    default: {
      const _exhaustive: never = s;
      return _exhaustive;
    }
  }
}

// 无返回值的 switch
function handle(s: Shape): void {
  switch (s.kind) {
    case "circle":
      drawCircle(s);
      break;
    case "rect":
      drawRect(s);
      break;
    default: {
      const _exhaustive: never = s;
      void _exhaustive;
    }
  }
}
```

在返回值的 switch 中采用 return 写法，在语句式 switch 中采用 void 写法。

## 用 `satisfies` 代替 `as`

`satisfies` 在校验类型的同时不会放宽字面量类型。

```ts
// 不要这样。会放宽类型，丢失字面量类型。
const config = { theme: "dark", cols: 3 } as Config;

// 应该这样。既校验类型，又保留字面量类型。
const config = { theme: "dark", cols: 3 } satisfies Config;
// config.theme 是字面量 "dark"，而不是 string
```

## 边界校验

在数据进入的边界处校验一次，内部代码直接信任类型。参见 **boundary-discipline** 原则 skill。

- **传输格式**（proto、JSON-RPC）：解析时启用 `ignoreUnknownFields`，避免向前兼容的改动破坏旧客户端。
- **持久化 JSON：** 使用带版本号的数据块，并在解析外层包裹 try/catch。
- **不要**在调用链深处重复校验。

## 从 schema 派生类型

当 `.proto`、OpenAPI 规范、GraphQL schema 或数据库迁移已经定义了数据结构时，直接从生成的类型派生，而不要重复声明。

```ts
// 不要这样。重复定义结构，schema 变更时会发生漂移。
type CheckSummary = {
  totalCount: number;
  checks: { name: string; status: string }[];
};
function renderChecks(s: CheckSummary) {
  /* ... */
}

// 应该这样。从生成的 schema 类型派生。
import type { ChecksMessage } from "<generated module>";
function renderChecks(s: Pick<ChecksMessage, "totalCount" | "checks">) {
  /* ... */
}
```

在手写新的 interface 之前，先考虑 `Pick`、`Omit`、`Parameters`、`ReturnType`、`Awaited`、`typeof`。

## 对象参数

```ts
// 不要这样。交换两个参数照样能通过编译。
openFile(uri, {
  startLineNumber: 10,
  startColumn: 1,
  endLineNumber: 10,
  endColumn: 1,
});

// 应该这样。与顺序无关，且自成文档。
openFile({
  uri,
  selection: {
    startLineNumber: 10,
    startColumn: 1,
    endLineNumber: 10,
    endColumn: 1,
  },
});
```

热路径除外：每帧渲染、分词器、解析器，或任何在紧凑循环中对分配开销敏感的场景。
