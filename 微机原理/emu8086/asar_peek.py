# -*- coding: utf-8 -*-
"""从 app.asar 中读取/列出文件（ASAR 格式：8 字节头 + pickle JSON + 文件数据区）"""
import struct, json, sys

ASAR = r"D:\Applications\DeepseekHarness\resources\app.asar"


def load_header():
    with open(ASAR, "rb") as f:
        head = f.read(8)
        _, b = struct.unpack("<II", head)
        f.seek(8)
        hdr = f.read(b)
    str_len = struct.unpack("<I", hdr[4:8])[0]
    header = json.loads(hdr[8:8 + str_len].decode("utf-8"))
    return header, 8 + b


def get_node(header, path):
    node = header
    for part in path.replace("\\", "/").strip("/").split("/"):
        if not part:
            continue
        node = node["files"][part]
    return node


def read_file(path):
    header, base = load_header()
    node = get_node(header, path)
    if "files" in node:
        raise IsADirectoryError(path)
    with open(ASAR, "rb") as f:
        f.seek(base + int(node["offset"]))
        return f.read(int(node["size"]))


def list_dir(path=""):
    header, _ = load_header()
    node = get_node(header, path) if path else header
    out = []
    for name, child in node.get("files", {}).items():
        out.append((name, "dir" if "files" in child else "file", child.get("size", 0)))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "ls":
        for name, kind, size in list_dir(sys.argv[2] if len(sys.argv) > 2 else ""):
            print("%-6s %10s  %s" % (kind, size, name))
    elif cmd == "cat":
        sys.stdout.write(read_file(sys.argv[2]).decode("utf-8", "replace"))
