#!/usr/bin/env python3
import argparse
import asyncio
import json
import re
from pathlib import Path

import aiohttp

WS_RE = re.compile(r"\s+")


def clean(text):
    return WS_RE.sub(" ", text.strip())


def prompt_for(source, target_lang):
    return (
        f"Translate the following text into {target_lang}. "
        "Note that you should only output the translated result without any additional explanation:\n\n"
        f"{source}"
    )


def valid_output(text, source, max_ratio=3.0):
    if not text:
        return False
    if len(text) < 1 or len(text) > max(32, len(source) * max_ratio):
        return False
    lowered = text.lower()
    if lowered.startswith(("translate the following", "translation:")):
        return False
    return True


async def call_teacher(session, url, payload, retries=3):
    last = None
    for attempt in range(retries):
        try:
            async with session.post(url, json=payload) as resp:
                if resp.status != 200:
                    last = f"http {resp.status}: {(await resp.text())[:300]}"
                    await asyncio.sleep(1 + attempt)
                    continue
                data = await resp.json()
                choice = data["choices"][0]
                return choice.get("message", {}).get("content", choice.get("text", ""))
        except Exception as exc:
            last = repr(exc)
            await asyncio.sleep(1 + attempt)
    raise RuntimeError(last or "teacher request failed")


async def worker(name, queue, session, args, out_file, stats, lock):
    url = args.server.rstrip("/") + "/v1/chat/completions"
    while True:
        item = await queue.get()
        if item is None:
            queue.task_done()
            return
        idx, direction, source = item
        target_lang = "Spanish" if direction == "en-es" else "English"
        payload = {
            "messages": [{"role": "user", "content": prompt_for(source, target_lang)}],
            "max_tokens": args.max_tokens,
            "temperature": args.temperature,
            "top_p": args.top_p,
            "top_k": args.top_k,
            "repeat_penalty": args.repetition_penalty,
            "stream": False,
        }
        try:
            raw = await call_teacher(session, url, payload)
            text = clean(raw)
            if valid_output(text, source, args.max_ratio):
                tag = "<to_es>" if direction == "en-es" else "<to_en>"
                row = {"input_text": f"{tag} {source}", "target_text": text, "direction": direction, "teacher": args.teacher_name, "task_key": f"{idx}:{direction}"}
                async with lock:
                    out_file.write(json.dumps(row, ensure_ascii=False) + "\n")
                    if idx % args.flush_every == 0:
                        out_file.flush()
                    stats["written"] += 1
            else:
                stats["invalid"] += 1
        except Exception as exc:
            stats["failed"] += 1
            async with lock:
                stats["errors"].append({"index": idx, "direction": direction, "error": str(exc)[:300]})
        finally:
            stats["done"] += 1
            if stats["done"] % args.log_every == 0:
                print(json.dumps({k: v for k, v in stats.items() if k != "errors"}, ensure_ascii=False), flush=True)
            queue.task_done()


def load_rows(path, max_pairs):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
            if max_pairs and len(rows) >= max_pairs:
                break
    return rows


def existing_progress(path):
    done = set()
    if not Path(path).exists():
        return done
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                key = json.loads(line).get("task_key")
                if key:
                    done.add(key)
            except json.JSONDecodeError:
                pass
    return done


async def main_async(args):
    rows = load_rows(args.input, args.max_pairs)
    tasks = []
    for idx, row in enumerate(rows):
        tasks.append((idx, "en-es", row["en"]))
        tasks.append((idx, "es-en", row["es"]))
    done_keys = existing_progress(args.output)
    if done_keys:
        before = len(tasks)
        tasks = [item for item in tasks if f"{item[0]}:{item[1]}" not in done_keys]
        print(f"resuming: completed={len(done_keys)} remaining={len(tasks)} of {before}")
    skip = len(done_keys)

    queue = asyncio.Queue(maxsize=args.concurrency * 4)

    async def feed_queue():
        for item in tasks:
            await queue.put(item)
        for _ in range(args.concurrency):
            await queue.put(None)

    feeder = asyncio.create_task(feed_queue())

    stats = {"done": 0, "written": 0, "invalid": 0, "failed": 0, "errors": []}
    lock = asyncio.Lock()
    timeout = aiohttp.ClientTimeout(total=args.timeout)
    conn = aiohttp.TCPConnector(limit=args.concurrency * 2)
    mode = "a" if skip else "w"
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    async with aiohttp.ClientSession(timeout=timeout, connector=conn) as session:
        with open(args.output, mode, encoding="utf-8") as out_file:
            workers = [asyncio.create_task(worker(i, queue, session, args, out_file, stats, lock)) for i in range(args.concurrency)]
            await queue.join()
            await asyncio.gather(*workers)
            out_file.flush()

    errors_path = Path(args.output).with_suffix(".errors.json")
    if stats["errors"]:
        errors_path.write_text(json.dumps(stats["errors"], indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k != "errors"}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/train.jsonl")
    parser.add_argument("--output", default="data/teacher_directional.jsonl")
    parser.add_argument("--server", default="http://127.0.0.1:8081")
    parser.add_argument("--teacher-name", default="hy-mt3-1.8b")
    parser.add_argument("--max-pairs", type=int, default=10000)
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--top-p", type=float, default=0.6)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--repetition-penalty", type=float, default=1.05)
    parser.add_argument("--max-ratio", type=float, default=3.0)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--flush-every", type=int, default=20)
    parser.add_argument("--log-every", type=int, default=100)
    parser.add_argument("--resume-from", type=int, default=None)
    args = parser.parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
