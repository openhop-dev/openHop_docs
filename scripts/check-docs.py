#!/usr/bin/env python3
"""Check a built docs site and example syntax, without network or runtime actions.

Run after npm run build. PyYAML is optional; --require-yaml makes its absence an
error rather than reporting YAML fences as unchecked. No example is executed.
"""
import argparse
import ast
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.targets = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.ids.add(attrs["name"])
        canonical = tag == "link" and "canonical" in (attrs.get("rel") or "").split()
        for key in ("href", "src", "poster"):
            if attrs.get(key):
                self.targets.append((attrs[key], canonical and key == "href"))
        srcset = attrs.get("srcset", "")
        # A data URL can contain commas: leave inline images to the browser.
        if srcset and not srcset.lstrip().startswith("data:"):
            self.targets.extend((part.strip().split()[0], False) for part in srcset.split(",") if part.strip())

    handle_startendtag = handle_starttag


def inspect_site(dist, origin):
    dist = Path(dist).resolve()
    pages = {p: Page(p.read_text(encoding="utf-8")) for p in sorted(dist.rglob("*.html"))}
    errors = []
    counts = Counter(html_pages=len(pages), internal_targets=0, external_targets=0)
    if not pages:
        return [f"No HTML in {dist}; build the site first"], dict(counts)
    site_host = urlsplit(origin).netloc
    for path, page in pages.items():
        relative = path.relative_to(dist).as_posix()
        route = "/" + (relative[:-10] if relative.endswith("index.html") else relative)
        for raw, canonical in page.targets:
            if raw.startswith(("mailto:", "tel:", "data:", "javascript:", "blob:")):
                continue
            parsed = urlsplit(urljoin(origin + route, raw))
            if parsed.scheme not in ("http", "https"):
                continue
            if parsed.netloc != site_host:
                counts["external_targets"] += 1
                continue
            # Starlight emits /404/ as the canonical metadata for 404.html,
            # but deliberately does not generate a navigable /404/ directory.
            # Only ignore that exact metadata; an actual /404/ link still fails.
            if relative == "404.html" and canonical and parsed.path == "/404/":
                continue
            counts["internal_targets"] += 1
            target = (dist / unquote(parsed.path).lstrip("/")).resolve()
            if not target.is_relative_to(dist):
                errors.append(f"{relative}: target escapes output tree: {raw}")
                continue
            if target.is_dir():
                target /= "index.html"
            elif not target.exists() and not target.suffix:
                target /= "index.html"
            if not target.is_file():
                errors.append(f"{relative}: missing target {raw}")
                continue
            fragment = unquote(parsed.fragment).split(":~:text=", 1)[0]
            if fragment and target.suffix == ".html":
                other = pages.get(target)
                if other is None or fragment not in other.ids:
                    errors.append(f"{relative}: missing fragment {raw}")
    return sorted(set(errors)), dict(counts)


def fenced_blocks(text):
    opened = None
    body = []
    for number, line in enumerate(text.splitlines(), 1):
        match = re.match(r"^\s{0,3}(`{3,}|~{3,})([^\n]*)$", line)
        if opened is None:
            if match:
                opened = (match[1], match[2].strip().split()[0] if match[2].strip() else "", number)
                body = []
        elif match and match[1][0] == opened[0][0] and len(match[1]) >= len(opened[0]) and not match[2].strip():
            yield opened[1], "\n".join(body) + "\n", opened[2]
            opened = None
        else:
            body.append(line)
    if opened is not None:
        raise ValueError(f"unclosed code fence at line {opened[2]}")


def inspect_examples(content, require_yaml=False):
    errors, unchecked = [], []
    counts = Counter(pages=0, fences=0)
    try:
        import yaml
    except ImportError:
        yaml = None
    if require_yaml and yaml is None:
        errors.append("PyYAML is required for --require-yaml; install it in an isolated validation environment")
    for path in sorted(Path(content).rglob("*")):
        if path.suffix not in (".md", ".mdx"):
            continue
        counts["pages"] += 1
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or len(text.split("---", 2)) < 3:
            errors.append(f"{path}: missing frontmatter")
        else:
            frontmatter = text.split("---", 2)[1]
            for field in ("title", "description"):
                if not re.search(rf"^{field}:\s*\S", frontmatter, re.MULTILINE):
                    errors.append(f"{path}: missing {field}")
            if yaml:
                try:
                    yaml.safe_load(frontmatter)
                except yaml.YAMLError as exc:
                    errors.append(f"{path}: invalid frontmatter: {exc}")
        try:
            blocks = list(fenced_blocks(text))
        except ValueError as exc:
            errors.append(f"{path}: {exc}")
            continue
        for language, body, line in blocks:
            counts["fences"] += 1
            label = f"{path}:{line} ({language or 'text'})"
            try:
                if language in ("bash", "sh", "shell"):
                    result = subprocess.run(["bash", "-n"], input=body, text=True, capture_output=True)
                    if result.returncode:
                        raise ValueError(result.stderr.strip())
                elif language in ("python", "py"):
                    ast.parse(body, filename=str(path))
                elif language == "json":
                    json.loads(body)
                elif language in ("yaml", "yml"):
                    if yaml is None:
                        unchecked.append(f"{label}: PyYAML unavailable")
                        continue
                    list(yaml.safe_load_all(body))
                else:
                    unchecked.append(f"{label}: language not syntax-checked")
                    continue
                counts[f"checked_{language}"] += 1
            except (ValueError, SyntaxError, OSError) as exc:
                errors.append(f"{label}: {exc}")
            except Exception as exc:
                # Includes parser-specific YAML errors without making PyYAML mandatory.
                errors.append(f"{label}: {type(exc).__name__}: {exc}")
    return errors, dict(counts), unchecked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--content", type=Path, default=Path("src/content/docs"))
    parser.add_argument("--origin", default="https://docs.openhop.dev")
    parser.add_argument("--require-yaml", action="store_true")
    args = parser.parse_args()
    links, site_counts = inspect_site(args.dist, args.origin)
    examples, example_counts, unchecked = inspect_examples(args.content, args.require_yaml)
    print(json.dumps({"site": site_counts, "examples": example_counts,
                      "unchecked_fences": unchecked, "errors": links + examples}, indent=2))
    return 1 if links or examples else 0


if __name__ == "__main__":
    raise SystemExit(main())
