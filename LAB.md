# 实战 · 从反例到代码审查

[返回首页](README.md) · [提示词库](PROMPTS.md)

用 Python 3.10+ 打开解压后的仓库目录。若系统中使用 `python3` 或 Windows 的 `py` 启动 Python，请替换命令开头的 `python`。

## 练习一 · AI 提出的修复能通过测试吗？

**场景**　一个收藏夹允许用户输入标签。搜索时大小写不敏感，显示时要保留用户第一次输入的拼写。旧代码只删除完全相同的字符串。

### 1. 先复现

```bash
python tags.py
```

把 [tags.py](tags.py) 中的 `original` 单独交给编程助手，使用[第 03 条提示词](PROMPTS.md)。先核对它给的反例，再看参考实现。

| 输入 | 期望值 | 验证的规则 |
| --- | --- | --- |
| `[" "]` | `[]` | 去除空白后不保留空串 |
| `["AI", "ai"]` | `["AI"]` | 忽略大小写，同时保留第一次的拼写 |
| `[" Git ", "AI", "git"]` | `["Git", "AI"]` | 先清理再比较，保留输入顺序 |
| `["Straße", "STRASSE"]` | `["Straße"]` | 用 Unicode 大小写折叠比较 |
| `["A I", "AI"]` | `["A I", "AI"]` | 保留标签内部空格 |

### 2. 验证候选实现

在练习副本中，仅替换 `normalize_tags` 函数，保留旧函数和测试。看过候选代码，确认没有读写文件或联网等无关操作，再运行下面的命令。

```bash
python -m unittest -v test_examples.TagsTests
```

预期 7 项测试通过。若出现失败，复制失败的输入、期望和实际结果，使用第 05 条提示词。不要通过修改期望值来迁就实现。

### 3. 解释取舍

参考实现把 `tag.casefold()` 放进集合用于比较，把去掉首尾空白的原始拼写放进列表用于显示。若直接返回集合，就无法靠这个实现保证首次出现的顺序。若直接返回小写列表，就丢掉了原来的拼写。

**加练**　给 `["\tGo", "go ", "Go Lang"]` 写一条测试。先预测结果，再运行。你能找出一条会让 `lower()` 与 `casefold()` 产生不同结果的测试吗？

## 练习二 · 预览一次模型审查请求

[review.py](review.py) 用 Python 标准库演示 OpenAI Responses API。默认只在本地构造 JSON，可以先不注册账号。

```bash
python review.py
python -m unittest -v test_examples.ReviewTests
```

先读输出中的 `input`。核对它只包含一道固定练习和示例函数。接着看 [test_examples.py](test_examples.py) 中的 `fake_response()`。它把一个非消息项放在文本之前，帮助验证解析代码是否依赖固定下标。

**验收**　预览显示“未发送请求”，5 项测试通过。测试用模拟连接验证了请求路径、文字拼接和错误处理，不能据此判断账号权限或真实服务是否可用。

### 可选 · 发出一次真实请求

这一节会向 OpenAI 发送示例并可能产生费用。先查看[开发者快速入门](https://developers.openai.com/api/docs/quickstart)和[价格表](https://developers.openai.com/api/docs/pricing/)。如果只想练习审查，直接复制预览中的题目即可。

1. 在自己的运行环境中配置 `OPENAI_API_KEY`。密钥只放在环境变量或密钥管理工具里，切勿提交到仓库。
2. 把下面两行中的 `MODEL_ID` 换成账号可用、支持 Responses API 的模型 ID。
3. 先执行第一行检查请求体，决定要付费请求时才执行第二行。

```bash
python review.py --model MODEL_ID
python review.py --model MODEL_ID --send
```

脚本只打印建议，不会自动执行返回的代码。它把 `store` 设为 `false`，并限制输出 token 数量。接口字段见 [Responses 参考](https://developers.openai.com/api/reference/resources/responses/methods/create/)。

| 现象 | 先检查什么 |
| --- | --- |
| 找不到 `tags.py` | 终端是否位于解压后包含三个 Python 文件的目录 |
| 看到离线预览 | 默认行为。此时不需要密钥。 |
| HTTP 401 / 403 | 环境变量是否在当前终端生效，账号是否有相应权限。不要打印密钥。 |
| HTTP 429 | 检查请求频率和可用额度，避免连续重试。 |
| 响应不完整 | 先检查输出上限与模型要求，再决定是否重试。 |

最后运行 `python -m unittest -v`，确认两组测试一起通过。检查 AI 的建议有没有解决你的反例，有没有改变原本正确的行为。
