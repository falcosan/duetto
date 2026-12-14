import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
FUNCTION_KEYS = {"where", "params", "dry_run", "run", "success", "data"}
WHERE = {"computer", "cloud"}
TYPE = re.compile(r"^(list\[[a-z_]+\]|[a-z_]+)$")
URL = re.compile(r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/([0-9a-f]{40})/(.+)$")
CARD_REFUSED = re.compile(r"\t|<[A-Za-z/]|\]\(|\]:|[‎‏‪-‮⁦-⁩]")
LIMIT = 2000

errors = []


def fail(where, message):
    errors.append(f"{where}: {message}")


def load(text, where):
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as error:
        fail(where, f"invalid YAML ({error})")
        return None


def check_lib(lib, where):
    if not isinstance(lib, dict) or set(lib) != {"schema", "call"}:
        fail(where, "lib holds schema and call and nothing else")
        return False
    return True


def check_power(power, schema, where):
    if not isinstance(power, dict) or set(power) != {"schema", "functions"}:
        fail(where, "a power holds schema and functions and nothing else")
        return {}
    if power["schema"] != schema:
        fail(where, f"schema {power['schema']} is not the schema of lib, {schema}")
    functions = power["functions"] if isinstance(power["functions"], dict) else {}
    if not functions:
        fail(where, "functions is empty")
    for name, function in functions.items():
        at = f"{where} {name}"
        if not isinstance(function, dict) or set(function) != FUNCTION_KEYS:
            fail(at, f"keys must be {', '.join(sorted(FUNCTION_KEYS))}")
            continue
        if function["where"] not in WHERE:
            fail(at, "where is computer or cloud")
        params = function["params"] if isinstance(function["params"], dict) else {}
        for param, spec in params.items():
            if not isinstance(spec, dict) or set(spec) != {"type", "ask"}:
                fail(f"{at} {param}", "a param holds type and ask")
            elif not TYPE.match(str(spec["type"])):
                fail(f"{at} {param}", "type is item or list[item]")
        for key in ("dry_run", "run", "success"):
            if not isinstance(function[key], str) or not function[key].strip():
                fail(at, f"{key} is plain words")
        if re.search(r"^\s*\d+[.)]\s", function["run"] or "", re.M):
            fail(at, "run has numbered steps")
        if not isinstance(function["data"], dict) or not function["data"]:
            fail(at, "data maps each field to what it holds")
    return functions


def git_show(sha, path):
    result = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{sha}:{path}"],
        capture_output=True,
        text=True,
    )
    return result.stdout if result.returncode == 0 else None


def check_channel(path, rules):
    where = str(path.relative_to(ROOT))
    text = path.read_text(encoding="utf-8").rstrip("\n")
    if len(text) > LIMIT:
        fail(where, f"{len(text)} characters, the limit is {LIMIT}")
    for match in CARD_REFUSED.finditer(text):
        fail(where, f"the instructions card refuses {match.group()!r}")
    channel = load(text, where)
    if not isinstance(channel, dict):
        return
    required = {"imports", "jobs", "rules"}
    if not required <= set(channel) or set(channel) - required - {"computers"}:
        fail(where, "keys are imports, jobs and rules, plus computers when a job has a computer step")
        return
    if channel["rules"] != rules:
        fail(where, "rules are not the rules of lib, word for word")
    imports = channel["imports"] if isinstance(channel["imports"], dict) else {}
    if "lib" not in imports:
        fail(where, "one import is named lib")
        return
    files = {}
    for name, url in imports.items():
        match = URL.match(str(url))
        if not match:
            fail(f"{where} {name}", "url is not a raw GitHub link pinned to a full commit sha")
            continue
        sha, file = match.groups()
        content = git_show(sha, file)
        if content is None:
            fail(f"{where} {name}", f"{file} is not in commit {sha}")
            continue
        files[name] = load(content, f"{where} {name}")
    if "lib" not in files or not check_lib(files["lib"], f"{where} lib"):
        return
    schema = files["lib"]["schema"]
    functions = {}
    for name, power in files.items():
        if name == "lib":
            continue
        for function, body in check_power(power, schema, f"{where} {name}").items():
            if function in functions:
                fail(where, f"function {function} appears in more than one import")
            functions[function] = body
    jobs = channel["jobs"] if isinstance(channel["jobs"], list) else []
    if not jobs:
        fail(where, "jobs is a list with at least one job")
    names = []
    needs_computer = False
    for job in jobs:
        if isinstance(job, str):
            names.append(job)
            steps = [job]
        elif isinstance(job, dict) and len(job) == 1:
            name, steps = next(iter(job.items()))
            names.append(name)
            steps = steps if isinstance(steps, list) else []
        else:
            fail(where, f"job {job!r} is a function name or a map of one job name to its steps")
            continue
        for step in steps:
            if isinstance(step, str):
                function, values = step, {}
            elif isinstance(step, dict) and len(step) == 1:
                function, values = next(iter(step.items()))
                values = values if isinstance(values, dict) else {}
            else:
                fail(where, f"step {step!r} is a function name, or one with a map of param values")
                continue
            if function not in functions:
                fail(where, f"{function} is not a function of the imported powers")
                continue
            for param in values:
                if param not in functions[function]["params"]:
                    fail(where, f"{function} has no param {param}")
            needs_computer = needs_computer or functions[function]["where"] == "computer"
    for name in set(names):
        if names.count(name) > 1:
            fail(where, f"job {name} appears more than once")
    if needs_computer != ("computers" in channel):
        fail(where, "computers is there exactly when a job has a computer step")
    if "computers" in channel:
        computers = channel["computers"]
        if not isinstance(computers, dict) or not computers or not all(
            isinstance(value, str) and value for value in computers.values()
        ):
            fail(where, "computers maps each computer name to its system_name")


def main():
    lib = load((ROOT / "lib.yaml").read_text(encoding="utf-8"), "lib.yaml")
    if not check_lib(lib, "lib.yaml"):
        return
    schema = lib["schema"]
    rules = lib["call"]["instructions"]["rules"]
    seen = {}
    for path in sorted(ROOT.glob("powers/*/power.yaml")):
        where = str(path.relative_to(ROOT))
        power = load(path.read_text(encoding="utf-8"), where)
        for function in check_power(power, schema, where):
            if function in seen:
                fail(where, f"function {function} is also in {seen[function]}")
            seen[function] = where
    for path in sorted(ROOT.glob("channels/*.yaml")):
        check_channel(path, rules)


main()
for error in errors:
    print(error)
print("ok" if not errors else f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
