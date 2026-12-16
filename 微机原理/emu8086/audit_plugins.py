# -*- coding: utf-8 -*-
"""审计 DSH desktop profile 里安装的所有插件：版本、bundle 登记、DSH 兼容性。"""
import json
import os
import sys

import semver

PROFILE = r"C:\Users\taiya\.dsh\profiles\desktop"
RUNTIME = "0.3.0-rc.1"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def dsh_requirements(pkg):
    """DSH 的判定：engines.dsh 优先，否则取对 @deepseek-ai/dsh* 的 peer 依赖。"""
    engines = (pkg.get("engines") or {}).get("dsh")
    if engines:
        return {"engines.dsh": engines}
    req = {}
    for name, rng in (pkg.get("peerDependencies") or {}).items():
        if name.startswith("@deepseek-ai/dsh"):
            req[name] = rng
    return req


def satisfies(version, rng):
    try:
        return semver.Version.parse(version) in semver.NpmSpec(rng)
    except Exception as e:  # 无法解析的范围按不满足处理，并标注
        return "ERR:%s" % e


def main():
    pkg_json = load_json(os.path.join(PROFILE, "package.json"))
    deps = pkg_json.get("dependencies") or {}
    bundles = ((pkg_json.get("dsh") or {}).get("profile") or {}).get("bundles") or []
    nm = os.path.join(PROFILE, "node_modules")

    rows = []
    for name in sorted(deps):
        p = os.path.join(nm, *name.split("/"), "package.json")
        if not os.path.exists(p):
            rows.append((name, "-", "", "未安装", "缺失", ""))
            continue
        pkg = load_json(p)
        ver = pkg.get("version", "?")
        has_bundle = bool((pkg.get("dsh") or {}).get("bundle"))
        reqs = dsh_requirements(pkg)
        if not reqs:
            compat = "无 DSH 要求"
        else:
            results = {k: satisfies(RUNTIME, v) for k, v in reqs.items()}
            bad = {k: v for k, v in results.items() if v is not True}
            compat = "OK" if not bad else "不兼容"
        rows.append((name, ver, "是" if has_bundle else "否",
                     "是" if name in bundles else "否", compat,
                     "; ".join("%s %s" % (k, v) for k, v in reqs.items())))

    w = [max(len(r[i]) for r in rows) for i in range(5)]
    print("运行时 DSH 版本:", RUNTIME)
    print()
    print("%-*s  %-*s  %-*s  %-*s  %-*s" % (
        w[0], "包名", w[1], "版本", w[2], "含bundle", w[3], "已登记", w[4], "兼容"))
    print("-" * (sum(w) + 10))
    for r in rows:
        print("%-*s  %-*s  %-*s  %-*s  %-*s" % (
            w[0], r[0], w[1], r[1], w[2], r[2], w[3], r[3], w[4], r[4]))
        if r[4] not in ("OK", "无 DSH 要求"):
            print("        要求: %s" % r[5])
    print()
    print("bundle 登记顺序:", " -> ".join(bundles))


if __name__ == "__main__":
    main()
