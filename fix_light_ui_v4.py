"""
fix_light_ui_v4.py - writes the latest (light) Profit Distribution screen straight into the ERP.

Run it in PowerShell (from any folder):

    python fix_light_ui_v4.py

It finds your ERP project (the folder with main.py), writes ui/views/profit_distribution_view.py,
deletes the old compiled copy, and ALSO updates every other copy of that screen it finds under the
same parent folder (a second "erp - Copy" folder is the usual reason a fix never shows up).
"""
import base64, os, py_compile, sys, zlib

DEFAULT = r"D:\softix\final version\erp plue plue final\erp - Copy"
REL = os.path.join("ui", "views", "profit_distribution_view.py")

PAYLOAD = """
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
vqYzbV3KnMh1J3TXrueaNOT/B7bFz4c=
"""


def find_roots():
    roots = []
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    first = arg or (os.getcwd() if os.path.exists(os.path.join(os.getcwd(), "main.py")) else DEFAULT)
    first = os.path.abspath(first)
    if not os.path.exists(os.path.join(first, "main.py")):
        sys.exit("ERROR: main.py nahi mila in: " + first + "\nIs script ko ERP folder se chalayein ya path likhein:\n"
                 '    python fix_light_ui_v4.py "D:\\path\\to\\erp folder"')
    roots.append(first)
    top = os.path.dirname(os.path.dirname(first))              # e.g. D:\softix\final version
    for base, dirs, files in os.walk(top):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", ".venv", "venv")]
        if os.path.basename(base) == "views" and "profit_distribution_view.py" in files \
                and base.endswith(os.path.join("ui", "views")):
            root = os.path.dirname(os.path.dirname(base))
            if os.path.abspath(root) not in [os.path.abspath(r) for r in roots]:
                roots.append(root)
    return roots


def main():
    data = zlib.decompress(base64.b64decode("".join(PAYLOAD.split())))
    assert b"light-v4" in data
    for root in find_roots():
        dst = os.path.join(root, REL)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(data)
        cache = os.path.join(os.path.dirname(dst), "__pycache__")
        if os.path.isdir(cache):
            for n in os.listdir(cache):
                if n.startswith("profit_distribution_view."):
                    try:
                        os.remove(os.path.join(cache, n))
                    except OSError:
                        pass
        py_compile.compile(dst, doraise=True, cfile=os.devnull) if False else py_compile.compile(dst, doraise=True)
        with open(dst, "r", encoding="utf-8") as f:
            ok = "light-v4" in f.read()
        print(("WRITTEN  " if ok else "PROBLEM  ") + dst)
    print("\nAb ERP ko poori tarah band karein aur dobara chalayein: python main.py")
    print("Terminal mein yeh line aani chahiye: Profit Distribution screen light-v4 loaded from ...")


if __name__ == "__main__":
    main()
