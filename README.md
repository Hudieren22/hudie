# hudie · AI 编程练习册

从一个有缺陷的 Python 函数开始，练习让 AI 找反例、写测试、审查代码，再亲手验证它的建议。

**[中文提示词](PROMPTS.md)　·　[实战步骤](LAB.md)　·　[测试用例](test_examples.py)**

## 先试一道题

```python
def original(tags: list[str]) -> list[str]:
    return list(dict.fromkeys(tags))
```

输入 `["  AI ", "ai", "Git", " ", "git", "中文", "中文"]`，要求输出 `["AI", "Git", "中文"]`。你会用多短的输入证明上面的函数有问题？

把代码和这句话一起发给编程助手，先观察它能否准确描述错误。

> 每个标签去掉首尾空白，跳过空标签，忽略大小写去重，保留首次出现的顺序和拼写。先给出一个最小反例，列出实际结果和期望结果，暂时不要改代码。

## 在本地验证

下载仓库并解压，在包含 `tags.py` 的目录打开终端。使用 Python 3.10 或更高版本，只需要标准库。以下命令都可离线运行，无需密钥。

```bash
python tags.py
python review.py
python -m unittest -v
```

| 入口 | 你会看到什么 |
| --- | --- |
| [tags.py](tags.py) | 同一组输入在旧实现和参考实现下的结果 |
| [review.py](review.py) | 一份完整的代码审查请求，默认仅预览 |
| [test_examples.py](test_examples.py) | 12 个测试，覆盖标签处理、离线预览、响应解析和异常分支 |
| [LAB.md](LAB.md) | 两个练习的操作步骤、验收标准和常见错误 |
| [PROMPTS.md](PROMPTS.md) | 10 段中文提示词，按读代码、改代码、交付排列 |

## 官方教程

按当前任务选一行开始。英文页面标有 EN。

| 想做什么 | 推荐入口 | 第一次练习 |
| --- | --- | --- |
| 使用 Codex | [快速入门 · EN](https://developers.openai.com/codex/quickstart) · [提示词 · EN](https://developers.openai.com/codex/prompting/) | 给出目标、涉及文件和验收命令，让它先提问再改动。 |
| 让助手遵守项目约定 | [Codex 与 AGENTS.md · EN](https://developers.openai.com/codex/guides/agents-md/) | 把测试命令和允许修改的范围写成明确约定。 |
| 在 GitHub 使用 Copilot | [快速入门](https://docs.github.com/zh/copilot/get-started/quickstart) · [提示工程](https://docs.github.com/zh/copilot/concepts/prompting/prompt-engineering) | 对比只说“修复”与给出反例后的回答。 |
| 在终端使用 Claude Code | [快速入门](https://code.claude.com/docs/zh-CN/quickstart) · [常见工作流程](https://code.claude.com/docs/zh-CN/common-workflows) | 让助手解释一个函数的调用关系，逐项核对证据。 |
| 补充自动化测试 | [Copilot 生成单元测试](https://docs.github.com/zh/copilot/tutorials/copilot-chat-cookbook/testing-code/generate-unit-tests) · [Python unittest](https://docs.python.org/zh-cn/3/library/unittest.html) | 给标签函数多写一个能暴露错误的断言。 |
| 从 Python 调用模型 | [OpenAI 快速入门 · EN](https://developers.openai.com/api/docs/quickstart) · [文本生成 · EN](https://developers.openai.com/api/docs/guides/text) | 对照第二个练习，检查请求体和输出结构。 |
| 对比另一种接口 | [DeepSeek 首次调用](https://api-docs.deepseek.com/zh-cn/) | 找出请求字段和回复文本位置的差异。 |

联网使用前先移除密钥、私人数据和无权分享的代码。真实 API 请求可能产生费用，详见[练习二](LAB.md)。
