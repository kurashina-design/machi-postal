"""Run the per-language examples of the website and keep the example pages in sync with them.

Each example in site/snippets has one file per language (.mjs, .py, .java) and the output all
three must print (.out). The last section of site/content/{en,ja}/examples/<name>.md shows them.

    python3 scripts/site_snippets.py check   # run all and compare (CI)
    python3 scripts/site_snippets.py write   # run all, then update .out and the pages

Both commands also run every call in site/content/*/docs and on the home page that is followed by a
comment with its result, in the language of the code block, and compare the two.

The examples run against the sources in this repository: the Node.js package through a link with
its name, the Python package as it is, and the Java sources compiled for Java 8. Java
snippets are the body of a main method: their import lines move to the top of a generated class.
"""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SNIPPETS = ROOT / "site" / "snippets"
CONTENT = ROOT / "site" / "content"
HEADINGS = {"en": ("## In each language", "Output:"), "ja": ("## 各言語で", "出力:")}
LANGUAGES = (("mjs", "js", "Node.js"), ("py", "python", "Python"), ("java", "java", "Java"))
UTF8 = {"PYTHONIOENCODING": "utf-8", "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}


def names():
    return sorted(path.stem for path in SNIPPETS.glob("*.mjs"))


def run(command, cwd, env=None):
    result = subprocess.run(command, cwd=cwd, env={**os.environ, **UTF8, **(env or {})},
                            capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, command))} failed:\n{result.stdout}{result.stderr}")
    return result.stdout


def run_node(name, work):
    scope = work / "node_modules" / "@kurashina-design"
    if not scope.exists():
        scope.mkdir(parents=True)
        (scope / "machi-postal").symlink_to(ROOT)
    shutil.copyfile(SNIPPETS / f"{name}.mjs", work / f"{name}.mjs")
    return run([os.environ.get("NODE", "node"), f"{name}.mjs"], work)


def run_python(name, work):
    return run([sys.executable, str(SNIPPETS / f"{name}.py")], work, {"PYTHONPATH": str(ROOT)})


def build_java(work, javac):
    classes = work / "classes"
    sources = [str(path) for path in (ROOT / "src/main/java").rglob("*.java")]
    run([javac, "--release", "8", "-Xlint:-options", "-encoding", "UTF-8", "-d", str(classes), *sources], work)
    return os.pathsep.join([str(classes), str(ROOT)])


def java_class(source):
    imports = [line for line in source.splitlines() if line.startswith("import ")]
    body = [line for line in source.splitlines() if not line.startswith("import ")]
    return "\n".join([
        *imports,
        "",
        "public class Snippet {",
        "  public static void main(String[] args) throws Exception {",
        *(f"    {line}" if line else "" for line in body),
        "  }",
        "}",
        "",
    ])


def run_java_source(source, folder, classpath, javac, java):
    (folder / "Snippet.java").write_text(java_class(source), encoding="utf-8")
    run([javac, "--release", "8", "-Xlint:-options", "-encoding", "UTF-8", "-cp", classpath, "Snippet.java"], folder)
    return run([java, "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8", "-cp",
                os.pathsep.join([".", classpath]), "Snippet"], folder)


def run_java(name, work, classpath, javac, java):
    folder = work / "java" / name
    folder.mkdir(parents=True)
    source = (SNIPPETS / f"{name}.java").read_text(encoding="utf-8")
    return run_java_source(source, folder, classpath, javac, java)


def outputs(javac, java):
    """Return problems, {name: output}, and the number of documented calls, after running everything."""
    problems, results = [], {}
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        classpath = build_java(work, javac)
        for name in names():
            printed = {
                "Node.js": run_node(name, work),
                "Python": run_python(name, work),
                "Java": run_java(name, work, classpath, javac, java),
            }
            for language, text in printed.items():
                if text != printed["Node.js"]:
                    problems.append(f"{name}: {language} prints\n{text}Node.js prints\n{printed['Node.js']}")
            results[name] = printed["Node.js"]
        wrong, calls = check_documents(work, classpath, javac, java)
    return problems + wrong, results, calls


def documented_calls():
    """Yield (language, place, call, result) for each call in the documents that is followed by its result."""
    blocks = [(path, *match) for path in sorted(CONTENT.glob("*/docs/*.md"))
              for match in re.findall(r"^```(js|python|java)\b[^\n]*\n(.*?)^```",
                                      path.read_text(encoding="utf-8"), re.M | re.S)]
    home = ROOT / "site/app/pages/index.vue"
    slots = {"node": "js", "python": "python", "java": "java"}
    blocks += [(home, slots[slot], code) for slot, code in
               re.findall(r'slot: "(\w+)",\n    code: `(.*?)`', home.read_text(encoding="utf-8"), re.S)]
    for path, language, code in blocks:
        mark = "#" if language == "python" else "//"
        lines = code.splitlines()
        for i, line in enumerate(lines):
            if not re.match(r"(Postal\.)?(lookup|autocomplete)\(|\[\.\.\.", line):
                continue
            result = []
            for following in lines[i + 1:]:
                if not following.startswith(mark):
                    break
                result.append(following[len(mark):].strip())
            yield language, f"{path.relative_to(ROOT)}: {line}", line.rstrip(";"), " ".join(result)


def check_documents(work, classpath, javac, java):
    """Return problems and the number of calls checked."""
    calls = list(documented_calls())
    problems = []
    printed = {}

    def of(language):
        return [call for call in calls if call[0] == language]

    # JavaScript has no single text form for objects, so the documented result is evaluated too.
    (work / "docs.mjs").write_text("\n".join([
        'import { autocomplete, lookup } from "@kurashina-design/machi-postal";',
        "const print = (value) => console.log(JSON.stringify(value));",
        *(f"print({call}); print({result or '{}'});" for _, _, call, result in of("js")),
    ]), encoding="utf-8")
    output = run([os.environ.get("NODE", "node"), "docs.mjs"], work).splitlines()
    printed["js"] = list(zip(output[::2], output[1::2]))

    program = "from machi_postal import autocomplete, lookup\n" + "\n".join(
        f"print(repr({call}))" for _, _, call, _ in of("python"))
    output = run([sys.executable, "-c", program], work, {"PYTHONPATH": str(ROOT)}).splitlines()
    printed["python"] = list(zip(output, (result for *_, result in of("python"))))

    folder = work / "java" / "docs"
    folder.mkdir(parents=True)
    source = "import jp.kurashina.machipostal.Postal;\n" + "\n".join(
        f"System.out.println(String.valueOf({call}));" for _, _, call, _ in of("java"))
    output = run_java_source(source, folder, classpath, javac, java).splitlines()
    printed["java"] = list(zip(output, (result for *_, result in of("java"))))

    for language, pairs in printed.items():
        if len(pairs) != len(of(language)) or not pairs:
            problems.append(f"{language}: {len(of(language))} calls, but {len(pairs)} results")
        for (_, place, _, _), (actual, documented) in zip(of(language), pairs):
            # Only the spacing of the code differs. Full-width spaces are data and must match.
            if actual.replace(" ", "") != documented.replace(" ", ""):
                problems.append(f"{place}\n  returns    {actual}\n  documented {documented}")
    return problems, len(calls)


def section(name, locale, output):
    heading, output_label = HEADINGS[locale]
    lines = [heading, "", "::code-group", ""]
    for extension, language, label in LANGUAGES:
        code = (SNIPPETS / f"{name}.{extension}").read_text(encoding="utf-8").rstrip("\n")
        lines += [f"```{language} [{label}]", code, "```", ""]
    lines += ["::", "", output_label, "", "```text", output.rstrip("\n"), "```", ""]
    return "\n".join(lines)


def page(name, locale, output):
    """Return the page with its last section replaced by the snippets."""
    path = CONTENT / locale / "examples" / f"{name}.md"
    text = path.read_text(encoding="utf-8")
    heading = HEADINGS[locale][0]
    start = text.find(f"\n{heading}\n")
    kept = text if start < 0 else text[: start + 1]
    return path, kept.rstrip("\n") + "\n\n" + section(name, locale, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("check", "write"))
    parser.add_argument("--javac", default=os.environ.get("JAVAC", "javac"), help="compiles for Java 8 (JDK 9 or later)")
    parser.add_argument("--java", default=os.environ.get("JAVA", "java"), help="runs the examples")
    args = parser.parse_args()

    problems, results, calls = outputs(args.javac, args.java)
    for name, output in results.items():
        expected = SNIPPETS / f"{name}.out"
        if args.command == "write" and not problems:
            expected.write_text(output, encoding="utf-8")
        elif not expected.exists() or expected.read_text(encoding="utf-8") != output:
            problems.append(f"{name}: the output differs from {expected.name}:\n{output}")
        for locale in HEADINGS:
            path, text = page(name, locale, output)
            if not path.exists():
                problems.append(f"{path.relative_to(ROOT)} is missing")
            elif args.command == "write" and not problems:
                path.write_text(text, encoding="utf-8")
            elif path.read_text(encoding="utf-8") != text:
                problems.append(f"{path.relative_to(ROOT)} is out of date: run `site_snippets.py write`")
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"{len(results)} examples print the same in Node.js, Python and Java, "
          f"and {calls} documented calls return what the pages say")
    return 0


if __name__ == "__main__":
    sys.exit(main())
