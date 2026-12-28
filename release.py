"""Version numbers and changelogs.

A version is <API generation>.<date Japan Post published the data>.<fix>,
for example 1.20261130.0. See CHANGELOG.md.

  release.py version [LAST_MODIFIED ...]  set the next version in all packages.
      Pass the Last-Modified headers of the Japan Post ZIP files after a data
      update, or nothing for a fix that keeps the data.
  release.py changelog [data]             move the unreleased changes under it.
      "data" says that the data changed, even if its date did not.
  release.py check [TAG]                  compare the packages (and the tag)
  release.py notes                        print the GitHub release notes
"""
import re
import sys
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).parent
JST = timezone(timedelta(hours=9))
FILES = {
    "package.json": r'(?m)^(  "version": ")([^"]+)',
    "pyproject.toml": r'(?m)^(version = ")([^"]+)',
    "pom.xml": r"(<artifactId>machi-postal</artifactId>\s*<version>)([^<]+)",
}
CHANGELOGS = {
    "CHANGELOG.md": ("Unreleased", "Changed",
                     "- Updated the bundled data to the Japan Post files published on {}."),
    "CHANGELOG.ja.md": ("未公開", "変更",
                        "- 同梱のデータを、日本郵便が {} に公表したものに更新しました。"),
}


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def write(name, text):
    (ROOT / name).write_text(text, encoding="utf-8")


def parse(version):
    if not re.fullmatch(r"[1-9]\d*\.\d{8}\.(0|[1-9]\d*)", version):
        raise SystemExit(f"Invalid version: {version}")
    major, date, fix = version.split(".")
    datetime.strptime(date, "%Y%m%d")
    return int(major), date, int(fix)


def current():
    versions = {name: re.search(pattern, read(name))[2] for name, pattern in FILES.items()}
    if len(set(versions.values())) != 1:
        raise SystemExit(f"Versions differ: {versions}")
    version = versions["package.json"]
    parse(version)
    return version


def releases(name):
    return re.findall(r"(?m)^## \[(\d+\.\d+\.\d+)\]", read(name))


def set_version(headers):
    version = current()
    major, date, fix = parse(version)
    # The two files can have different dates. The later one describes the set.
    new = max((parsedate_to_datetime(h).astimezone(JST).strftime("%Y%m%d") for h in headers),
              default=date)
    if new < date:
        raise SystemExit(f"The data is older ({new}) than version {version}")
    if new > date:
        version = f"{major}.{new}.0"
    elif version in releases("CHANGELOG.md"):
        version = f"{major}.{date}.{fix + 1}"
    for name, pattern in FILES.items():
        write(name, re.sub(pattern, lambda m: m[1] + version, read(name), count=1))
    print(version)


def finish_changelogs(new_data):
    version = current()
    date = parse(version)[1]
    today = datetime.now(JST).strftime("%Y-%m-%d")
    texts = {}
    for name, (unreleased, changed, data_line) in CHANGELOGS.items():
        previous = releases(name)
        if version in previous:
            raise SystemExit(f"{name} already has {version}")
        head, mark, rest = read(name).partition(f"## [{unreleased}]\n")
        if not mark:
            raise SystemExit(f"{name} has no [{unreleased}] section")
        body, following, older = rest.partition("\n## [")
        body = body.strip()
        if previous and (new_data or parse(previous[0])[1] != date):
            line = data_line.format(f"{date[:4]}-{date[4:6]}-{date[6:]}")
            if f"### {changed}\n" in body:
                body = body.replace(f"### {changed}\n\n", f"### {changed}\n\n{line}\n", 1)
            else:
                body = f"### {changed}\n\n{line}\n\n{body}".strip()
        if not body:
            raise SystemExit(f"{name} has no unreleased changes")
        texts[name] = f"{head}{mark}\n## [{version}] - {today}\n\n{body}\n{following}{older}"
    for name, text in texts.items():
        write(name, text)


def check(tag=None):
    version = current()
    if tag is not None:
        if tag != f"v{version}":
            raise SystemExit(f"Expected the tag v{version}, not {tag}")
        for name in CHANGELOGS:
            if releases(name)[:1] != [version]:
                raise SystemExit(f"{version} is not the latest release in {name}")


NOTES = """{en}

### Packages

- Java: [`jp.kurashina:machi-postal:{version}`](https://central.sonatype.com/artifact/jp.kurashina/machi-postal/{version})
- Node.js: [`@kurashina-design/machi-postal@{version}`](https://www.npmjs.com/package/@kurashina-design/machi-postal/v/{version})
- Python: [`machi-postal=={version}`](https://pypi.org/project/machi-postal/{version}/)

## 日本語

{ja}"""


def notes():
    version = current()
    texts = []
    for name in CHANGELOGS:
        section = re.search(rf"(?ms)^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", read(name))
        if not section:
            raise SystemExit(f"{name} has no {version}")
        # GitHub shows every line break in release notes, so join wrapped lines.
        texts.append(re.sub(r"\n +(?![-* ])", " ", section[1].strip()))
    print(NOTES.format(version=version, en=texts[0], ja=texts[1]))


if __name__ == "__main__":
    command, *args = sys.argv[1:] or [""]
    if command == "version":
        set_version(args)
    elif command == "changelog" and args in ([], ["data"]):
        finish_changelogs(bool(args))
    elif command == "check" and len(args) < 2:
        check(*args)
    elif command == "notes" and not args:
        notes()
    else:
        raise SystemExit(__doc__)
