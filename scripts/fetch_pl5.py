#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取排列五最新开奖，更新 docs/data/pl5.json（供 GitHub Pages 页面同源读取）

在 GitHub Actions 里每天自动运行；本地也可直接跑：python scripts/fetch_pl5.py
只用标准库，无需安装依赖。
"""

import json
import os
import re
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "docs", "data", "pl5.json")

API = ("https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry"
       "?gameNo=350133&provinceId=0&pageSize=30&isVerify=1&pageNo={page}")
XML = "https://kaijiang.500.com/static/info/kaijiang/xml/plw/list.xml"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"),
    "Referer": "https://www.sporttery.cn/",
    "Accept": "application/json, text/plain, */*",
}


def get(url, timeout=15):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def norm_issue(s):
    """4001 与 04001 视为同一期，统一成不带前导零的形式"""
    t = str(s).strip()
    return str(int(t)) if t.isdigit() else t


def digits5(s):
    d = re.sub(r"[^0-9]", "", str(s))
    return d[:5] if len(d) >= 5 else None


def from_sporttery(pages=2):
    out = []
    for p in range(1, pages + 1):
        try:
            raw = get(API.format(page=p))
            j = json.loads(raw)
        except Exception as exc:
            print("  官方接口第 %d 页失败：%s" % (p, exc))
            break
        items = (j.get("value") or {}).get("list") or []
        for it in items:
            num = digits5(it.get("lotteryDrawResult", ""))
            if not num:
                continue
            out.append([norm_issue(it.get("lotteryDrawNum", "")),
                        str(it.get("lotteryDrawTime", ""))[:10], num])
        if len(items) < 30:
            break
    return out


def from_500():
    raw = get(XML, 20)
    out = []
    for tag in re.findall(r"<row[^>]*/?>", raw):
        mi = re.search(r'expect="(\d+)"', tag)
        mo = re.search(r'opencode="([\d,\s]+)"', tag)
        mt = re.search(r'opentime="([\d-]+)', tag)
        if not (mi and mo):
            continue
        num = digits5(mo.group(1))
        if num:
            out.append([norm_issue(mi.group(1)), mt.group(1) if mt else "", num])
    return out


def main():
    old = []
    if os.path.exists(DATA):
        try:
            with open(DATA, "r", encoding="utf-8") as f:
                old = json.load(f)
        except Exception as exc:
            print("  旧数据读取失败（将重建）：%s" % exc)

    got, src = [], ""
    try:
        got = from_sporttery(2)
        if got:
            src = "体彩官方"
    except Exception as exc:
        print("  官方接口异常：%s" % exc)
    if not got:
        try:
            got = from_500()
            src = "500.com XML"
        except Exception as exc:
            print("  备用源异常：%s" % exc)

    print("  抓到 %d 条（来源：%s），本地旧数据 %d 条" % (len(got), src or "无", len(old)))

    merged = {}
    for r in old:
        if r and len(r) >= 3:
            merged[norm_issue(r[0])] = [norm_issue(r[0]), str(r[1]), str(r[2])]
    for r in got:
        merged[r[0]] = r
    rows = [merged[k] for k in sorted(merged, key=lambda x: int(x) if x.isdigit() else 0)]
    if not rows:
        print("！没有任何数据，放弃写入")
        return 2
    if not got:
        # 所有数据源都失败：明确报错（Actions 会显示红叉），而不是假装成功
        print("！所有数据源均抓取失败，未写入任何数据")
        return 2

    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    with open(DATA, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
    print("  已写入 %s（%d 期，最新 %s → %s）" % (
        os.path.relpath(DATA, ROOT), len(rows), rows[-1][0], rows[-1][2]))
    old_last = old[-1][0] if old else "-"
    print("  对比：原最新 %s 期 → 现最新 %s 期（%s）" % (
        old_last, rows[-1][0], "有新增" if rows[-1][0] != old_last else "无新增"))
    return 0


if __name__ == "__main__":
    t0 = time.time()
    print("更新排列五数据 …")
    rc = main()
    print("  用时 %.1f 秒" % (time.time() - t0))
    sys.exit(rc)