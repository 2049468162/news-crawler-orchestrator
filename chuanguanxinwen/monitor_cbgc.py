'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

import argparse
import hashlib
import json
import os
import re
import time
from datetime import datetime
from html import unescape
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple
from urllib.parse import urljoin

import requests


def _parse_request_message_file(path: Path) -> Tuple[Dict[str, str], Dict[str, str]]:
    headers: Dict[str, str] = {}
    cookies: Dict[str, str] = {}

    if not path.exists():
        return headers, cookies

    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    for line in lines[1:]:
        if not line.strip():
            break
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip()
        if not k:
            continue

        if k.lower() == "cookie":
            parts = [p.strip() for p in v.split(";")]
            for part in parts:
                if not part or "=" not in part:
                    continue
                ck, cv = part.split("=", 1)
                cookies[ck.strip()] = cv.strip()
            continue

        if k.lower() in {"host", "connection", "content-length"}:
            continue

        if k.lower() == "accept-encoding":
            continue

        headers[k] = v

    return headers, cookies


def _strip_tags(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    return unescape(text).strip()


def _md5(text: str) -> str:
    return hashlib.md5(text.encode("utf-8"), usedforsecurity=False).hexdigest()


def _parse_channel_articles(html: str, base_url: str) -> List[Dict[str, str]]:
    pattern = re.compile(
        r"<li[^>]*data-id=\"(?P<id>\d+)\"[^>]*>.*?"
        r"<a[^>]+href=\"(?P<href>/news/\d+)\"[^>]*>.*?"
        r"<div class=\"listTitle\">\s*<h2>\s*(?P<title>.*?)\s*</h2>",
        re.S,
    )

    out: List[Dict[str, str]] = []
    for m in pattern.finditer(html):
        news_id = m.group("id")
        href = m.group("href")
        title = _strip_tags(m.group("title"))
        url = urljoin(base_url, href)
        out.append({"id": news_id, "title": title, "url": url})

    seen = set()
    deduped: List[Dict[str, str]] = []
    for item in out:
        if item["url"] in seen:
            continue
        seen.add(item["url"])
        deduped.append(item)

    return deduped


def _extract_article_time(html: str) -> Optional[str]:
    m = re.search(r'class=\"articleTime\"[^>]*>\s*([^<]+?)\s*<', html)
    if not m:
        return None
    return _strip_tags(m.group(1))


def _load_store(path: Path) -> Tuple[List[dict], set]:
    if not path.exists():
        return [], set()

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return [], set()

    if isinstance(data, dict) and isinstance(data.get("items"), list):
        items = data["items"]
    elif isinstance(data, list):
        items = data
    else:
        items = []

    hashes = {str(it.get("hash")) for it in items if isinstance(it, dict) and it.get("hash")}
    return items, hashes


def _atomic_write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def monitor(
    channel_url: str,
    request_file_channel: Path,
    request_file_article: Optional[Path],
    output_json: Path,
    interval_sec: float,
) -> None:
    channel_headers, channel_cookies = _parse_request_message_file(request_file_channel)

    article_headers: Dict[str, str] = dict(channel_headers)
    article_cookies: Dict[str, str] = dict(channel_cookies)

    if request_file_article is not None:
        h2, c2 = _parse_request_message_file(request_file_article)
        article_headers.update(h2)
        article_cookies.update(c2)

    if "Referer" not in channel_headers:
        channel_headers["Referer"] = channel_url

    session = requests.Session()
    items, known_hashes = _load_store(output_json)

    while True:
        try:
            resp = session.get(channel_url, headers=channel_headers, cookies=channel_cookies, timeout=15)
            resp.raise_for_status()
            resp.encoding = resp.encoding or "utf-8"
            html = resp.text

            articles = _parse_channel_articles(html, channel_url)
            for a in articles:
                h = _md5(a["url"])
                if h in known_hashes:
                    print(f"标题已存在: {a['title']}")
                    continue

                a_resp = session.get(a["url"], headers=article_headers, cookies=article_cookies, timeout=15)
                a_resp.raise_for_status()
                a_resp.encoding = a_resp.encoding or "utf-8"
                article_time = _extract_article_time(a_resp.text)

                record = {
                    "hash": h,
                    "id": a.get("id"),
                    "title": a.get("title"),
                    "url": a.get("url"),
                    "article_time": article_time,
                    "first_seen": datetime.now().isoformat(timespec="seconds"),
                }

                items.append(record)
                known_hashes.add(h)
                _atomic_write_json(output_json, {"items": items})
                print(f"新增: {record['title']} | {record['article_time']} | {record['url']}")

        except KeyboardInterrupt:
            return
        except Exception as e:
            print(f"错误: {e}")

        time.sleep(interval_sec)


def main(argv: Optional[Iterable[str]] = None) -> int:
    base_dir = Path(__file__).resolve().parent
    xin_dir = base_dir / "xin"

    p = argparse.ArgumentParser()
    p.add_argument("--channel-url", default="https://cbgc.scol.com.cn/channel_Njkyj")
    p.add_argument("--interval", type=float, default=0.5)
    p.add_argument("--output", default=str(base_dir / "cbgc_articles.json"))

    p.add_argument(
        "--request-channel",
        default=str(xin_dir / "[4] request_cbgc.scol.com.cn_message.txt"),
    )
    p.add_argument(
        "--request-article",
        default=str(xin_dir / "[17] request_cbgc.scol.com.cn_message.txt"),
    )

    args = p.parse_args(list(argv) if argv is not None else None)

    monitor(
        channel_url=args.channel_url,
        request_file_channel=Path(args.request_channel),
        request_file_article=Path(args.request_article) if args.request_article else None,
        output_json=Path(args.output),
        interval_sec=args.interval,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
