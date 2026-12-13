"""练习二：预览代码审查请求。只有明确指定 --send 才会联网。"""

import argparse
import json
import os
import sys
from http.client import HTTPException, HTTPSConnection

TASK = """请审查下面这段 Python 代码。输入是字符串列表。
要求逐个去掉首尾空白，跳过空标签，忽略大小写去重，并保留首次出现的顺序和拼写。
给出一个最小反例，写明实际值和期望值，再提出最小修复与两条 unittest 断言。
不要声称已经执行测试。

def original(tags: list[str]) -> list[str]:
    return list(dict.fromkeys(tags))
"""


def payload(model: str) -> dict:
    return {
        "model": model,
        "input": TASK,
        "max_output_tokens": 1500,
        "store": False,
    }


def read_text(response: dict) -> str:
    """从原始 Responses JSON 中提取文字，跳过非消息项。"""
    if response.get("status") != "completed":
        raise ValueError("响应未完成，请检查模型、输出限制与请求状态。")
    parts = []
    for item in response.get("output", []):
        if item.get("type") == "message":
            for part in item.get("content", []):
                if part.get("type") == "output_text":
                    parts.append(part["text"])
    text = "\n".join(parts).strip()
    if not text:
        raise ValueError("响应中没有可显示的文字。")
    return text


def request_review(data: dict, api_key: str) -> str:
    """发送一次固定示例，不读取工作区，也不执行模型输出。"""
    connection = HTTPSConnection("api.openai.com", timeout=60)
    try:
        connection.request(
            "POST",
            "/v1/responses",
            body=json.dumps(data, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}，请核对密钥、模型权限和额度。")
        return read_text(json.load(response))
    finally:
        connection.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--model", help="可用于 Responses API 的模型 ID")
    parser.add_argument("--send", action="store_true", help="发送一次真实请求，可能产生费用")
    args = parser.parse_args(argv)
    if not args.send:
        print("离线预览，未发送请求")
        print(json.dumps(payload(args.model or "<模型 ID>"), ensure_ascii=False, indent=2))
        return 0
    if not args.model or not args.model.strip():
        parser.error("发送时需要用 --model 指定模型 ID。")
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        parser.error("未设置 OPENAI_API_KEY 环境变量。请勿把密钥写进代码。")
    try:
        print(request_review(payload(args.model), key))
    except RuntimeError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, HTTPException, ValueError, TypeError, AttributeError, KeyError):
        print("网络异常或响应不完整。请先检查连接，再核对返回格式与输出限制。", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
