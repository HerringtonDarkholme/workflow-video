"""Convert a PyTorch zip checkpoint (codec.pth) to safetensors WITHOUT torch.

A restricted unpickler: only the globals a plain tensor state dict needs are allowed
(OrderedDict, torch._utils._rebuild_tensor_v2 / _rebuild_parameter, torch *Storage
types). Anything else raises, so the pickle cannot run code.

    ../../papers/projects/hd-intro/scripts/py.sh -P ../channel/scripts/convert_codec.py inspect codec.pth
    ../../papers/projects/hd-intro/scripts/py.sh -P ../channel/scripts/convert_codec.py convert codec.pth codec.safetensors [subkey]
"""
import collections, io, pickle, pickletools, sys, zipfile
import numpy as np

DTYPES = {
    "FloatStorage": np.float32, "HalfStorage": np.float16, "DoubleStorage": np.float64,
    "BFloat16Storage": "bf16", "LongStorage": np.int64, "IntStorage": np.int32,
    "ShortStorage": np.int16, "CharStorage": np.int8, "ByteStorage": np.uint8, "BoolStorage": np.bool_,
}


def pickle_globals(raw: bytes) -> set:
    found, strings = set(), []
    for op, arg, _ in pickletools.genops(io.BytesIO(raw)):
        if op.name in ("SHORT_BINUNICODE", "BINUNICODE", "UNICODE"):
            strings.append(arg)
        if op.name == "GLOBAL":
            found.add(arg.replace(" ", "."))
        if op.name == "STACK_GLOBAL":
            found.add(".".join(strings[-2:]))
    return found


BF16 = set()


class StorageType:
    def __init__(self, name): self.name = name


class Tensor:
    def __init__(self, storage, offset, size, stride):
        self.storage, self.offset, self.size, self.stride = storage, offset, tuple(size), tuple(stride)


def rebuild_tensor(storage, offset, size, stride, *rest):
    return Tensor(storage, offset, size, stride)


def rebuild_parameter(data, requires_grad=False, backward_hooks=None, *rest):
    return data


SAFE = {
    ("collections", "OrderedDict"): collections.OrderedDict,
    ("torch._utils", "_rebuild_tensor_v2"): rebuild_tensor,
    ("torch._utils", "_rebuild_parameter"): rebuild_parameter,
}


class Restricted(pickle.Unpickler):
    def __init__(self, f, zf, prefix):
        super().__init__(f)
        self.zf, self.prefix, self.cache = zf, prefix, {}

    def find_class(self, module, name):
        if (module, name) in SAFE:
            return SAFE[(module, name)]
        if module == "torch" and name in DTYPES:
            return StorageType(name)
        raise pickle.UnpicklingError(f"refused global {module}.{name}")

    def persistent_load(self, pid):
        kind, stype, key, location, numel = pid
        assert kind == "storage", pid
        if key not in self.cache:
            raw = self.zf.read(f"{self.prefix}/data/{key}")
            dt = DTYPES[stype.name]
            if dt == "bf16":
                arr = (np.frombuffer(raw, np.uint16).astype(np.uint32) << 16).view(np.float32)
                BF16.add(id(arr))
            else:
                arr = np.frombuffer(raw, dt)
            self.cache[key] = arr
        return self.cache[key]


def load(path):
    zf = zipfile.ZipFile(path)
    pkl = next(n for n in zf.namelist() if n.endswith("/data.pkl"))
    prefix = pkl[: -len("/data.pkl")]
    raw = zf.read(pkl)
    return Restricted(io.BytesIO(raw), zf, prefix).load(), raw


def to_array(t: Tensor) -> np.ndarray:
    item = t.storage.itemsize
    return np.lib.stride_tricks.as_strided(
        t.storage[t.offset:], shape=t.size, strides=[s * item for s in t.stride]
    ).copy()


def flatten(obj, prefix=""):
    if isinstance(obj, Tensor):
        yield prefix, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, f"{prefix}.{k}" if prefix else str(k))


if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    zf = zipfile.ZipFile(path)
    pkl = next(n for n in zf.namelist() if n.endswith("/data.pkl"))
    print("files in zip:", len(zf.namelist()), "| pickle:", pkl)
    print("pickle globals:", sorted(pickle_globals(zf.read(pkl))))
    obj, _ = load(path)
    if mode == "inspect":
        top = list(obj.keys()) if isinstance(obj, dict) else type(obj).__name__
        print("top-level:", top[:20] if isinstance(top, list) else top)
        items = list(flatten(obj))
        print("tensors:", len(items), "| params:", sum(int(np.prod(t.size)) for _, t in items))
        for k, t in items[:8]:
            print(" ", k, t.size)
    else:
        dest = sys.argv[3]
        sub = sys.argv[4] if len(sys.argv) > 4 else None
        if sub:
            obj = obj[sub]
        import mlx.core as mx
        weights = {}
        for k, t in flatten(obj):
            a = mx.array(to_array(t))
            weights[k] = a.astype(mx.bfloat16) if id(t.storage) in BF16 else a
        print("dtypes:", sorted({str(v.dtype) for v in weights.values()}))
        mx.save_safetensors(dest, weights)
        print("wrote", dest, len(weights), "tensors")
