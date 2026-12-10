"""读取 MNIST 的 idx.gz 文件。返回归一化后的 float32 图像和 int64 标签。"""

import gzip
import os
import struct
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data", "MNIST")
MIRROR = "https://ossci-datasets.s3.amazonaws.com/mnist/"
FILES = ["train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz",
         "t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz"]


def _ensure(fname):
    path = os.path.join(DATA_DIR, fname)
    if not os.path.exists(path):
        os.makedirs(DATA_DIR, exist_ok=True)
        print("下载 %s ..." % fname)
        urllib.request.urlretrieve(MIRROR + fname, path)
    return path


def _read_idx(path):
    with gzip.open(path, "rb") as file:
        data = file.read()
    # IDX 头部最后一个字节是维数，之后每个维度用 4 字节存长度。
    ndim = struct.unpack(">I", data[:4])[0] & 0xFF
    offset = 4 + 4 * ndim
    shape = struct.unpack(f">{ndim}I", data[4:offset])
    return np.frombuffer(data, dtype=np.uint8, offset=offset).reshape(shape)


def load_mnist():
    """返回 (Xtr, ytr, Xte, yte)，图像已归一化到 [0,1]，shape (N,28,28)。"""
    train_images, train_labels, test_images, test_labels = [_ensure(name) for name in FILES]
    Xtr = _read_idx(train_images).astype("float32") / 255.0
    ytr = _read_idx(train_labels).astype("int64")
    Xte = _read_idx(test_images).astype("float32") / 255.0
    yte = _read_idx(test_labels).astype("int64")
    return Xtr, ytr, Xte, yte
