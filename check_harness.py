"""Check the live harness against v1/H.layers.json. python3 check_harness.py ROOT [ROOT ...]

ROOT holds the harness files at the paths that "modules" names. A departure that is not an exception fails, and so
does an exception that no longer applies: each repair removes its exception.
"""
import ast
import json
import posixpath
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHELL_RUN = re.compile(r"(?:tools|scripts)/([\w-]+)\.(?:py|sh|mjs)\b")
SHELL_IMPORT = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import\s|import\s+([\w., ]+?)\s*(?:#.*)?$)", re.M)
SCRIPT_IMPORT = re.compile(r"""(?:\bfrom\s+|\bimport\s*\(?\s*)['"]([^'"$\n]+)['"]""")


def python_source(source):
    """(code without comments and docstrings, imported names), with the programs held in strings."""
    tree = ast.parse(source)
    names = set()
    trees = [tree]
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and "import " in node.value:
            try:
                trees.append(ast.parse(node.value))
            except SyntaxError:
                pass
    for t in trees:
        for node in ast.walk(t):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.add(node.module or "")
            body = getattr(node, "body", None)
            if isinstance(body, list) and body and isinstance(body[0], ast.Expr) \
                    and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                body[0] = ast.Pass()
    return ast.unparse(tree), names


def read(path, name):
    """(code, targets): targets are harness files by path, and other names as they are written."""
    source = path.read_text()
    if name.endswith(".py"):
        return python_source(source)
    if name.endswith(".sh"):
        code = re.sub(r"^\s*#.*$", "", source, flags=re.M)
        names = {m.group(0) for m in SHELL_RUN.finditer(code)}
        for one, many in SHELL_IMPORT.findall(code):
            names.update([one] if one else [n.strip() for n in many.split(",")])
        return code, names
    code = re.sub(r"/\*.*?\*/|^[ \t]*//[^\n]*", "", source, flags=re.S | re.M)
    return code, set(SCRIPT_IMPORT.findall(code))


def resolve(name, target, modules, stems):
    if target in modules:
        return target
    if target.startswith("."):
        base = posixpath.normpath(posixpath.join(posixpath.dirname(name), target))
        return next((base + e for e in ("", ".ts", ".mjs", ".d.mts") if base + e in modules), base)
    if "/" in target and target.endswith((".py", ".sh", ".mjs")):
        return next((m for m in modules if m.endswith(target)), target)
    return stems.get(target, target)


def departures(root, policy, classes):
    """Yield (file, target) for each departure among the files of root that the policy names."""
    modules, layers = policy["modules"], policy["layers"]
    stems = {Path(m).stem: m for m in modules if m.endswith(".py")}
    free = tuple(policy["free_imports"])
    for name, layer in modules.items():
        path = root / name
        if not path.is_file():
            continue
        code, names = read(path, name)
        rule = layers[layer]
        if rule.get("program"):
            continue
        for written in names:
            if not written or written in sys.stdlib_module_names or written.split(".")[0] in sys.stdlib_module_names \
                    or written.startswith(free):
                continue
            target = resolve(name, written, modules, stems)
            if target == name:
                continue
            if target in modules:
                if modules[target] not in rule["may"]:
                    yield name, target
            elif not (written.startswith(("tools/", "scripts/")) and written in policy["published"]):
                yield name, "program:" + target
        for kind, spec in policy["reach"].items():
            if layer not in spec.get("allowed", []) and re.search(spec["pattern"], code):
                yield name, "reach:" + kind
        for command in set(re.findall(r"""["']cmd["']?\s*:\s*["'](\w+)["']""", code)):
            if classes.get(command) == "change" and command not in rule.get("change", []):
                yield name, "change:" + command


def violations(roots, policy, classes):
    """Departures without an exception, stale exceptions and files outside the registry, over all of roots."""
    found, present = set(), set()
    for root in roots:
        found.update(departures(root, policy, classes))
        present.update(m for m in policy["modules"] if (root / m).is_file())
        for pattern in policy["sources"]:
            for path in root.glob(pattern):
                if path.relative_to(root).as_posix() not in policy["modules"]:
                    yield f"harness file without a layer: {path.relative_to(root).as_posix()}"
    for name in sorted(set(policy["modules"]) - present):
        yield f"registered file not found: {name}"
    allowed = {(n, t) for n, targets in policy["allowed_external_includes"].items() for t in targets}
    for name, target in sorted(found - allowed):
        yield f"{name} ({policy['modules'][name]}) -> {target}"
    for name, target in sorted(allowed - found):
        yield f"obsolete exception, remove it: {name} -> {target}"


def load():
    policy = json.loads((HERE / "v1/H.layers.json").read_text())
    commands = json.loads((HERE / "v1/core-api.json").read_text())["commands"]
    ops = json.loads((HERE / "v1/registry.json").read_text())["operations"]
    shared = set(ops["Controller JSON"]) & set(ops["Scanner"])  # the literal does not say which interface it is for
    return policy, {name: spec["class"] for name, spec in commands.items() if name not in shared}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    errors = list(violations([Path(a).resolve() for a in sys.argv[1:]], *load()))
    if errors:
        sys.exit("Harness departures:\n" + "\n".join(errors))
    print("PASS: harness layers")
