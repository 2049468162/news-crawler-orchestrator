'''
Python 程序免责声明
本程序由【作者】开发，仅提供技术学习与合法合规使用。
严禁将本程序用于任何违反国家法律法规、侵犯他人合法权益的违法违规行为。
'''

import hashlib
import json
import os
import sys
import time
import argparse
from datetime import datetime, timezone, timedelta
from urllib.parse import parse_qs, urlparse

import requests


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _log(tag: str, msg: str) -> None:
    print(f"[{_now_str()}][{tag}] {msg}")


def _ts_ms_to_str(ts_ms: int) -> str:
    tz = timezone(timedelta(hours=8))
    return datetime.fromtimestamp(ts_ms / 1000, tz=tz).strftime("%Y-%m-%d %H:%M:%S")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _load_existing_records(json_path: str) -> tuple[list[dict], set[str]]:
    records: list[dict] = []
    seen: set[str] = set()
    if not os.path.exists(json_path):
        return records, seen

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            records = [x for x in data if isinstance(x, dict)]
    except Exception:
        return [], set()

    for obj in records:
        link = obj.get("原文链接")
        stable_key = ""
        if isinstance(link, str) and link:
            try:
                qs = parse_qs(urlparse(link).query)
                eid = (qs.get("eid") or [""])[0]
                stable_key = eid or link
            except Exception:
                stable_key = link

        if stable_key:
            h = _sha256(stable_key)
            obj["链接哈希"] = h
            seen.add(h)

    return records, seen


def _save_records_atomic(json_path: str, records: list[dict]) -> None:
    tmp_path = json_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, json_path)


def _ensure_stdout_utf8() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def _ensure_output_dir(output_path: str) -> None:
    output_dir = os.path.dirname(os.path.abspath(output_path))
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)


def _normalize_history_hashes(output_path: str, records: list[dict], tag: str) -> None:
    need_rewrite = False
    for obj in records:
        h = obj.get("链接哈希")
        if not (isinstance(h, str) and len(h) == 64):
            need_rewrite = True
            break
    if need_rewrite:
        _save_records_atomic(output_path, records)
        _log(tag, "已对历史数据进行哈希规范化并重新保存")


def _post_get_subject(session: requests.Session, page: int, page_size: int, subject_id: int, channel_type: int, timeout: float) -> dict:
    url = "https://api-v6.thecover.cn/wap/getSubject"
    params = {
        "vno": "3.5.0",
        "timestamp": str(int(time.time() * 1000)),
    }
    data = {
        "subject_id": subject_id,
        "channel_type": channel_type,
        "page": page,
        "page_size": page_size,
    }
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://m.thecover.cn",
        "Referer": "https://m.thecover.cn/",
    }

    resp = session.post(url, params=params, data={"data": json.dumps(data, ensure_ascii=False)}, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def _post_get_subject_info(session: requests.Session, subject_id: int, timeout: float) -> dict:
    url = "https://api-v6.thecover.cn/wap/getSubjectInfo"
    params = {
        "vno": "3.5.0",
        "timestamp": str(int(time.time() * 1000)),
    }
    data = {"subject_id": subject_id}
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://m.thecover.cn",
        "Referer": "https://m.thecover.cn/",
    }

    resp = session.post(url, params=params, data={"data": json.dumps(data, ensure_ascii=False)}, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def _extract_and_write_items(
    *,
    tag: str,
    items: list[dict],
    records: list[dict],
    seen: set[str],
    output_path: str,
    news_detail_url_template: str,
    video_detail_url_template: str,
) -> int:
    new_count = 0
    for it in items:
        title = (it or {}).get("news_title") or ""
        eid = (it or {}).get("eid") or ""
        external_url = (it or {}).get("external_url") or ""
        happen_time = (it or {}).get("happen_time")
        has_video = bool((it or {}).get("has_video"))

        if external_url:
            stable_key = external_url
            link = external_url
        elif eid:
            if has_video:
                stable_link = video_detail_url_template.format(eid=eid)
            else:
                stable_link = news_detail_url_template.format(eid=eid)
            link = stable_link + f"&timestamp={int(time.time() * 1000)}"
            stable_key = eid
        else:
            continue

        link_hash = _sha256(stable_key)
        if link_hash in seen:
            continue

        ts_str = ""
        if isinstance(happen_time, int):
            ts_str = _ts_ms_to_str(happen_time)

        row = {
            "文章标题": title,
            "原文链接": link,
            "原文时间": ts_str,
            "链接哈希": link_hash,
        }

        records.append(row)
        _save_records_atomic(output_path, records)
        seen.add(link_hash)
        new_count += 1
        _log(tag, f"新增：{title}（已写入）")

    return new_count


def run_pinglun_forever(
    output_path: str,
    interval_seconds: float,
    timeout: float,
    subject_id: int = 8749,
    channel_type: int = 13,
    page_size: int = 15,
    max_pages_per_round: int = 3,
    news_detail_url_template: str = "https://m.thecover.cn/news_details.html?eid={eid}",
    video_detail_url_template: str = "https://m.thecover.cn/video_details.html?eid={eid}",
) -> None:
    tag = "封面评论"
    _ensure_stdout_utf8()
    _ensure_output_dir(output_path)

    records, seen = _load_existing_records(output_path)
    _log(tag, f"已加载历史数据条数：{len(records)}")
    _log(tag, f"已加载历史去重哈希数量：{len(seen)}")
    _normalize_history_hashes(output_path, records, tag)

    session = requests.Session()

    round_no = 0
    while True:
        round_no += 1
        round_new = 0
        _log(tag, f"开始第 {round_no} 轮抓取")

        for page in range(1, max_pages_per_round + 1):
            try:
                payload = _post_get_subject(
                    session=session,
                    page=page,
                    page_size=page_size,
                    subject_id=subject_id,
                    channel_type=channel_type,
                    timeout=timeout,
                )
                items = (((payload or {}).get("data") or {}).get("list") or [])
                _log(tag, f"第 {page} 页返回 {len(items)} 条")

                if items:
                    round_new += _extract_and_write_items(
                        tag=tag,
                        items=items,
                        records=records,
                        seen=seen,
                        output_path=output_path,
                        news_detail_url_template=news_detail_url_template,
                        video_detail_url_template=video_detail_url_template,
                    )

                time.sleep(interval_seconds)
            except requests.RequestException as e:
                _ = e
                _log(tag, "请求失败（可能是网络异常、被限制或超时），稍后继续")
                time.sleep(interval_seconds)
            except Exception as e:
                _ = e
                _log(tag, "解析或写入失败，稍后继续")
                time.sleep(interval_seconds)

        _log(tag, f"第 {round_no} 轮结束，本轮新增 {round_new} 条，累计去重哈希 {len(seen)}")


def run_both_forever(
    *,
    output_path_pinglun: str,
    output_path_yiyishuo: str,
    interval_seconds: float,
    timeout: float,
    pinglun_subject_id: int = 8749,
    pinglun_channel_type: int = 13,
    pinglun_page_size: int = 15,
    pinglun_max_pages_per_round: int = 3,
    yiyishuo_subject_id: int = 12359,
    news_detail_url_template: str = "https://m.thecover.cn/news_details.html?eid={eid}",
    video_detail_url_template: str = "https://m.thecover.cn/video_details.html?eid={eid}",
) -> None:
    tag_pinglun = "封面评论"
    tag_yiyishuo = "有一说一"

    _ensure_stdout_utf8()
    _ensure_output_dir(output_path_pinglun)
    _ensure_output_dir(output_path_yiyishuo)

    merge_json = os.path.abspath(output_path_pinglun) == os.path.abspath(output_path_yiyishuo)
    if merge_json:
        records_pinglun, seen_pinglun = _load_existing_records(output_path_pinglun)
        records_yiyishuo, seen_yiyishuo = records_pinglun, seen_pinglun
        _log(tag_pinglun, f"已加载历史数据条数：{len(records_pinglun)}")
        _log(tag_pinglun, f"已加载历史去重哈希数量：{len(seen_pinglun)}")
        _normalize_history_hashes(output_path_pinglun, records_pinglun, tag_pinglun)
        _log("总控", f"已启用JSON合并：有一说一将写入 {output_path_pinglun}")
    else:
        records_pinglun, seen_pinglun = _load_existing_records(output_path_pinglun)
        _log(tag_pinglun, f"已加载历史数据条数：{len(records_pinglun)}")
        _log(tag_pinglun, f"已加载历史去重哈希数量：{len(seen_pinglun)}")
        _normalize_history_hashes(output_path_pinglun, records_pinglun, tag_pinglun)

        records_yiyishuo, seen_yiyishuo = _load_existing_records(output_path_yiyishuo)
        _log(tag_yiyishuo, f"已加载历史数据条数：{len(records_yiyishuo)}")
        _log(tag_yiyishuo, f"已加载历史去重哈希数量：{len(seen_yiyishuo)}")
        _normalize_history_hashes(output_path_yiyishuo, records_yiyishuo, tag_yiyishuo)

    session_pinglun = requests.Session()
    session_yiyishuo = requests.Session()

    round_no = 0
    while True:
        round_no += 1
        new_pinglun = 0
        new_yiyishuo = 0

        _log("总控", f"开始第 {round_no} 轮抓取（封面评论 + 有一说一）")

        try:
            for page in range(1, pinglun_max_pages_per_round + 1):
                payload = _post_get_subject(
                    session=session_pinglun,
                    page=page,
                    page_size=pinglun_page_size,
                    subject_id=pinglun_subject_id,
                    channel_type=pinglun_channel_type,
                    timeout=timeout,
                )
                items = (((payload or {}).get("data") or {}).get("list") or [])
                _log(tag_pinglun, f"第 {page} 页返回 {len(items)} 条")
                if items:
                    new_pinglun += _extract_and_write_items(
                        tag=tag_pinglun,
                        items=items,
                        records=records_pinglun,
                        seen=seen_pinglun,
                        output_path=output_path_pinglun,
                        news_detail_url_template=news_detail_url_template,
                        video_detail_url_template=video_detail_url_template,
                    )
                time.sleep(interval_seconds)

            payload = _post_get_subject_info(session=session_yiyishuo, subject_id=yiyishuo_subject_id, timeout=timeout)
            groups = (((payload or {}).get("data") or {}).get("list") or [])
            _log(tag_yiyishuo, f"分组数量：{len(groups)}")
            for g in groups:
                gname = (g or {}).get("category_name") or ""
                items = (g or {}).get("news") or []
                _log(tag_yiyishuo, f"读取分组：{gname}，条数：{len(items)}")
                if items:
                    new_yiyishuo += _extract_and_write_items(
                        tag=tag_yiyishuo,
                        items=items,
                        records=records_yiyishuo,
                        seen=seen_yiyishuo,
                        output_path=output_path_yiyishuo,
                        news_detail_url_template=news_detail_url_template,
                        video_detail_url_template=video_detail_url_template,
                    )
            time.sleep(interval_seconds)

            _log("总控", f"第 {round_no} 轮结束：封面评论新增 {new_pinglun} 条（累计哈希 {len(seen_pinglun)}），有一说一新增 {new_yiyishuo} 条（累计哈希 {len(seen_yiyishuo)}）")

        except KeyboardInterrupt:
            _log("总控", "检测到你手动停止（Ctrl+C），程序已退出")
            return
        except requests.RequestException as e:
            _ = e
            _log("总控", "请求失败（可能是网络异常、被限制或超时），稍后继续")
            time.sleep(interval_seconds)
        except Exception as e:
            _ = e
            _log("总控", "解析或写入失败，稍后继续")
            time.sleep(interval_seconds)


def run_yiyishuo_forever(
    output_path: str,
    interval_seconds: float,
    timeout: float,
    subject_id: int = 12359,
    news_detail_url_template: str = "https://m.thecover.cn/news_details.html?eid={eid}",
    video_detail_url_template: str = "https://m.thecover.cn/video_details.html?eid={eid}",
) -> None:
    tag = "有一说一"
    _ensure_stdout_utf8()
    _ensure_output_dir(output_path)

    records, seen = _load_existing_records(output_path)
    _log(tag, f"已加载历史数据条数：{len(records)}")
    _log(tag, f"已加载历史去重哈希数量：{len(seen)}")
    _normalize_history_hashes(output_path, records, tag)

    session = requests.Session()

    round_no = 0
    while True:
        round_no += 1
        round_new = 0
        _log(tag, f"开始第 {round_no} 轮抓取")

        try:
            payload = _post_get_subject_info(session=session, subject_id=subject_id, timeout=timeout)
            groups = (((payload or {}).get("data") or {}).get("list") or [])
            _log(tag, f"分组数量：{len(groups)}")

            for g in groups:
                gname = (g or {}).get("category_name") or ""
                items = (g or {}).get("news") or []
                _log(tag, f"读取分组：{gname}，条数：{len(items)}")
                if items:
                    round_new += _extract_and_write_items(
                        tag=tag,
                        items=items,
                        records=records,
                        seen=seen,
                        output_path=output_path,
                        news_detail_url_template=news_detail_url_template,
                        video_detail_url_template=video_detail_url_template,
                    )

            time.sleep(interval_seconds)
        except requests.RequestException as e:
            _ = e
            _log(tag, "请求失败（可能是网络异常、被限制或超时），稍后继续")
            time.sleep(interval_seconds)
        except Exception as e:
            _ = e
            _log(tag, "解析或写入失败，稍后继续")
            time.sleep(interval_seconds)

        _log(tag, f"第 {round_no} 轮结束，本轮新增 {round_new} 条，累计去重哈希 {len(seen)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["pinglun", "yiyishuo", "both"], default="both")
    parser.add_argument("--interval", type=float, default=0.5)
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--output", type=str, default="")
    parser.add_argument("--output_pinglun", type=str, default="")
    parser.add_argument("--output_yiyishuo", type=str, default="")
    args = parser.parse_args()

    try:
        if args.mode == "pinglun":
            out = args.output or args.output_pinglun or "fengmian_pinglun.json"
            run_pinglun_forever(output_path=out, interval_seconds=args.interval, timeout=args.timeout)
        elif args.mode == "yiyishuo":
            out = args.output or args.output_yiyishuo or "fengmian_yiyishuo.json"
            run_yiyishuo_forever(output_path=out, interval_seconds=args.interval, timeout=args.timeout)
        else:
            out_p = args.output_pinglun or "fengmian_pinglun.json"
            out_y = args.output_yiyishuo or out_p
            run_both_forever(
                output_path_pinglun=out_p,
                output_path_yiyishuo=out_y,
                interval_seconds=args.interval,
                timeout=args.timeout,
            )
    except KeyboardInterrupt:
        _log("总控", "检测到你手动停止（Ctrl+C），程序已退出")
