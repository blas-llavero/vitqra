"""Exercise a freshly built host adapter without models or external requests."""
import ctypes as c
from pathlib import Path
import sys


def check(path):
    lib = c.CDLL(str(path.resolve(strict=True)))
    lib.vitqra_llm_create.restype = c.c_void_p
    for func in (lib.vitqra_llm_cancel, lib.vitqra_llm_destroy):
        func.argtypes = [c.c_void_p]
        func.restype = None
    generate = lib.vitqra_llm_generate
    generate.argtypes = [c.c_void_p] + [c.c_char_p] * 5 + [
        c.POINTER(c.c_char), c.c_int32, c.POINTER(c.c_int32)]
    generate.restype = c.c_int32
    if lib.vitqra_llm_abi() != 1:
        raise RuntimeError("Unexpected adapter ABI")
    job = lib.vitqra_llm_create()
    if not job:
        raise RuntimeError("Job allocation failed")
    try:
        output = c.create_string_buffer(b"old", 32)
        flag = c.c_int32(1)
        args = (b"", b"", b"", b"", b"fixture", output, len(output), c.byref(flag))
        if generate(None, *args) != -1:
            raise RuntimeError("Null job accepted")
        lib.vitqra_llm_cancel(job)
        if generate(job, *args) != -2 or output.value or flag.value:
            raise RuntimeError("Pre-cancelled generation did not clear output and stop")
    finally:
        lib.vitqra_llm_destroy(job)
    print("Host ABI, invalid input and pre-cancellation passed")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
