"""Check a matched Greybeard and Phoenix source pair without radio access."""
import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from check_layers import violations

HERE = Path(__file__).resolve().parent
V = HERE / "v1"


def require(condition, label):
    if not condition:
        raise ValueError(label)


def match(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label} difference: {set(actual) ^ set(expected) or 'changed values'}")


def guide(directory):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.glob("*.page")}


def ste_guide(pin, folders):
    """Check the STE cards in each folder's ste/ against pin. Without a pin there must be none."""
    pages = {}
    if pin.is_file():
        pages = {name: digest for digest, name in map(str.split, pin.read_text().splitlines())}
    for folder in folders:
        match(guide(folder / "ste"), pages, str(folder / "ste"))
    return len(pages)


def controller(path):
    tree = ast.parse(path.read_text())
    fn, = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "control_answer"]
    names = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Dict) and n.values and isinstance(n.values[0], ast.Attribute):
            names.update(ast.literal_eval(k) for k in n.keys)
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and n.value.id == "handlers":
            if isinstance(n.slice, ast.Constant):
                names.add(n.slice.value)
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Tuple):
            names.update(ast.literal_eval(n.iter))
        if isinstance(n, ast.Compare) and ast.unparse(n.left) == "req.get('cmd')" and isinstance(n.ops[0], ast.Eq):
            names.add(ast.literal_eval(n.comparators[0]))
    return names


def sis_check(g, p, spec, operations):
    sys.path.insert(0, str(g / "tools"))
    import sis
    st = {"tx_mode": 1, "confirm": 1}
    dst, src = sis.address_field(0x102), sis.address_field(0x103)
    args = dict(bind_request=(3, 0, st), bind_accepted=(3, 2048), bind_rejected=(3,),
                unbind_request=(), unbind_indication=(1,), keep_alive=(),
                unidata_request=(2, 3, dst, st, 60 // sis.TTL_UNIT_S, b"hi"),
                unidata_indication=(2, 3, dst, 1, 3, src, b"hi"),
                unidata_confirm=(3, dst, b"hi"), unidata_rejected=(1, 3, dst, b"hi"),
                local_sent=(b"hi",))
    expected = dict(line.split() for line in (V / spec["vectors"]).read_text().splitlines())
    match({name: getattr(sis, name)(*values).hex() for name, values in args.items()},
          expected, "controller frames")
    require(sis.TTL_UNIT_S == spec["ttl_unit_seconds"] and sis.MTU == spec["controller"]["mtu_bytes"],
            "controller TTL or MTU")
    for item in operations:
        name, number = item.split()
        require(getattr(sis, name) == int(number.strip("()")), item)
    for name, value in expected.items():
        frame = bytes.fromhex(value)
        require(value.startswith(spec["prefix_hex"]) and int.from_bytes(frame[3:5], "big") == len(frame)-5,
                name)
        sis.decode(frame[5:])
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "probe"
        subprocess.run(["c++", "-std=c++17", "-I", g / "src", "-I", p / "src",
                        HERE / "sis_probe.cpp", p / "src/s5066.cpp", "-o", exe], check=True)
        output = subprocess.check_output([exe], text=True)
        match(dict(line.split() for line in output.splitlines()), expected, "native frames")


def check(g, phoenix):
    p, web = phoenix / "src/appliance-core", g / "apps/gale-web"
    registry = json.loads((V / "registry.json").read_text())
    spec = json.loads((V / "interfaces.json").read_text())
    for repo, root in [("G", g), ("P", p)]:
        for source, copy in [(V / f"{repo}.layers.json", "layers.json"), (HERE / "check_layers.py", "check_layers.py")]:
            require(source.read_bytes() == (root / "tests" / copy).read_bytes(), f"{repo} stale {copy}")
        policy = json.loads((V / f"{repo}.layers.json").read_text())
        require(set(policy["modules"].values()) <= registry["modules"].keys(), "unknown module")
        errors = list(violations(root / "src", policy))
        require(not errors, "\n".join(errors))
    operator = spec["operator"]
    api = (V / operator["commands"]).read_bytes()
    pages = {name: digest for digest, name in map(str.split, (V / operator["guide"]).read_text().splitlines())}
    for root, folder in [(p / "api", p / "guide"), (web / "src/core", web / "src/core/core-guide")]:
        require((root / "core-api.json").read_bytes() == api, f"API drift in {root}")
        match(guide(folder), pages, str(folder))
    ste = ste_guide(V / "guide-ste.sha256", [p / "guide", web / "src/core/core-guide"])
    for script in ["core-api", "core-guide"]:
        subprocess.run(["node", f"scripts/{script}.mjs", "check", phoenix], cwd=web, check=True)
    ops = registry["operations"]
    match(controller(g / "tools/gale_rx.py"), set(ops[spec["station"]["operations"]]), "controller")
    scanner = (g / "src/control_socket.h").read_text()
    match(set(re.findall(r'\bk\s*==\s*"([^"]+)"', scanner)), set(ops[spec["scanner"]["operations"]]), "scanner")
    sis_check(g, p, spec["sis"], ops[spec["sis"]["operations"]])
    print(f"PASS: native layers, API, {len(pages)} pages, {ste} STE cards, controller, scanner and SIS")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("greybeard", type=Path)
    parser.add_argument("phoenix", type=Path)
    options = parser.parse_args()
    check(options.greybeard.resolve(), options.phoenix.resolve())
