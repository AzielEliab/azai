"""One-shot Ask Jeeves (J.E.E.V.E.S.) turn on the standalone ground-up local core."""

from azai.runtime import Runtime

if __name__ == "__main__":
    rt = Runtime()
    out = rt.chat("What is AZAI?", model="local")
    print(out["content"])
    print("receipt", out["receipt"])
