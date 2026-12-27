"""Generate upstream 61kaChow cases. Replace only the campus-only reference executable."""

import sys
from pathlib import Path


def reference(a_path, b_path, out_path):
    import numpy as np

    def read(path):
        rows, cols = np.fromfile(path, dtype="<u4", count=2)
        return np.fromfile(path, dtype="<u4", offset=8).reshape(int(rows), int(cols))

    a, b = read(a_path), read(b_path)
    windows = np.lib.stride_tricks.sliding_window_view(a, b.shape)
    # Valid convolution. Match the original 32-bit arithmetic, including overflow.
    result = np.einsum("ijkl,kl->ij", windows, b[::-1, ::-1], dtype=np.uint32)
    with out_path.open("wb") as f:
        np.asarray(result.shape, dtype="<u4").tofile(f)
        result.astype("<u4", copy=False).tofile(f)


def main():
    sys.path.insert(0, str(Path.cwd() / "tools"))
    import framework

    if not framework.oracle_path.is_file():
        print("未找到 Hive 参考程序，使用本站的参考结果生成器。")
        framework.run_oracle = reference
    import staff_tests  # noqa: F401  Register the course's tests.

    for case in sys.argv[1:]:
        print("生成原课输入", case, flush=True)
        framework.all_tests["test_" + case].generate()


if __name__ == "__main__":
    main()
