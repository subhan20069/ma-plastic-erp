from pathlib import Path
import ast

path = Path("ui/views/purchase_view.py")
backup = Path("ui/views/purchase_view_backup.py")

source = path.read_text(encoding="utf-8-sig")
lines = source.splitlines(keepends=True)

# PurchaseView class locate karo
class_index = next(
    (i for i, line in enumerate(lines)
     if line.strip() == "class PurchaseView(QWidget):"),
    None
)

if class_index is None:
    raise SystemExit("ERROR: PurchaseView class nahi mili.")

# __init__ method locate karo
init_index = next(
    (i for i in range(class_index + 1, len(lines))
     if lines[i].strip().startswith("def __init__(")),
    None
)

if init_index is None:
    raise SystemExit("ERROR: __init__ method nahi mila.")

# receive_goods_dialog locate karo
receive_index = next(
    (i for i in range(init_index, len(lines))
     if lines[i].strip().startswith("def receive_goods_dialog(")),
    None
)

if receive_index is None:
    raise SystemExit("ERROR: receive_goods_dialog nahi mila.")

# Backup pehle banao
if not backup.exists():
    backup.write_text(source, encoding="utf-8")

# receive_goods_dialog se pehle ke methods class ke andar indent karo.
fixed = lines[:init_index]

for line in lines[init_index:receive_index]:
    if line.strip():
        fixed.append("    " + line)
    else:
        fixed.append(line)

# receive_goods_dialog ko uski original nesting se nikaalo,
# phir class method ke level par indent karo.
for line in lines[receive_index:]:
    if line.strip():
        if line.startswith("    "):
            line = line[4:]
        fixed.append("    " + line)
    else:
        fixed.append(line)

candidate = "".join(fixed)

# Syntax check: fail hone par original file change nahi hogi.
try:
    tree = ast.parse(candidate)
except SyntaxError as exc:
    raise SystemExit(
        f"ERROR: Repair verify nahi hui: {exc}\n"
        "Original file change nahi hui."
    )

cls = next(
    (node for node in tree.body
     if isinstance(node, ast.ClassDef)
     and node.name == "PurchaseView"),
    None
)

if cls is None:
    raise SystemExit("ERROR: PurchaseView class verify nahi hui.")

methods = {
    node.name for node in cls.body
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
}

required = {
    "__init__",
    "_build_ui",
    "refresh_orders",
    "change_selected_status",
    "receive_goods_dialog",
}

missing = required - methods

if missing:
    raise SystemExit(
        "ERROR: Required methods abhi class ke andar nahi hain: "
        + ", ".join(sorted(missing))
        + "\nOriginal file change nahi hui."
    )

path.write_text(candidate, encoding="utf-8")
print("SUCCESS: Indentation repair ho gayi.")
print("SUCCESS: Required methods verify ho gaye.")
print("Backup:", backup)
