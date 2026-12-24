"""Assemble disposable, remote-free compatibility builds from committed sources."""
import argparse
import shutil
import subprocess
from pathlib import Path

from check import HERE, V, check, require

TREES = {"G": "ea0b7356a53f8c0dbf3e78af3f2148ff9e6bc043",
         "P": "618d35c8200118c9206c594f966b85099841a218"}


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], text=True).strip()


def copy_pages(source, target):
    """Copy the English cards and the STE cards in ste/. The source must have every card the target has."""
    def cards(root):
        return {f.relative_to(root) for f in [*root.glob("*.page"), *root.glob("ste/*.page")]}
    require(cards(target) <= cards(source), f"Missing guide pages in {source}")
    for name in cards(source):
        (target / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, target / name)


def assemble(greybeard, phoenix, apps, web, destination):
    destination.mkdir(parents=True, exist_ok=False)
    for key, source in [("G", greybeard), ("P", phoenix)]:
        root = destination / key
        git(destination, "clone", "--quiet", "--no-hardlinks", "--no-checkout", source.resolve(), key)
        git(root, "remote", "remove", "origin")
        require(git(root, "rev-parse", "HEAD^{tree}") == TREES[key], f"Unexpected {key} source tree")
        git(root, "checkout", "--quiet", "--detach", "HEAD")
        project = root if key == "G" else root / "src/appliance-core"
        shutil.copyfile(HERE / "check_layers.py", project / "tests/check_layers.py")
        shutil.copyfile(V / f"{key}.layers.json", project / "tests/layers.json")
        build = project / "CMakeLists.txt"
        anchor = "if(BUILD_TESTING)" if key == "G" else "enable_testing()"
        hook = """find_package(Python3 QUIET COMPONENTS Interpreter)
if(Python3_Interpreter_FOUND)
  add_test(NAME layer_dependencies COMMAND "${Python3_EXECUTABLE}" -B
           "${CMAKE_CURRENT_SOURCE_DIR}/tests/check_layers.py")
endif()"""
        if key == "G":
            hook = "\n".join("  " + line for line in hook.splitlines())
        content = build.read_text()
        require(anchor in content, f"Missing CTest hook in {build}")
        build.write_text(content.replace(anchor, anchor + "\n" + hook, 1))
    core = destination / "P/src/appliance-core"
    browser = destination / "G/apps/gale-web/src"
    shutil.copyfile(V / "core-api.json", core / "api/core-api.json")
    for source, target in [(apps / "guide", core / "guide"),
                           (web / "src/core/core-guide", browser / "core/core-guide")]:
        # Require complete child snapshots, including all original pages.
        copy_pages(source, target)
    for name in ["core/core-api.json", "core/core-api.gen.ts",
                 "sheet-render.tags.classic.json", "sheet-render.tags.new.json"]:
        shutil.copyfile(web / "src" / name, browser / name)
    check(destination / "G", destination / "P")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("greybeard", "phoenix", "apps", "web", "destination"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    assemble(*(value.resolve() for value in vars(args).values()))
