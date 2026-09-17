#!/usr/bin/env python3
"""Export a ZCode repo-wiki (wiki.json) into markdown suitable for a git wiki.

Turns the 58 generated pages into one .md file per page plus the special pages
GitHub and Gitea wikis understand:

  <Page Title>.md   one per page, markdown verbatim
  Home.md           landing page with a table of contents
  _Sidebar.md       navigation, grouped by the catalog tree's section headings
  _Footer.md        provenance (repo, revision the wiki describes)

The generated markdown cites source files as relative links with line ranges
(e.g. `src/core/pty-manager.ts#L1-L305`), which resolve to nothing inside a
wiki. `--blob-base` rewrites each one into an absolute permalink pinned to a
revision. Run with no --blob-base to leave them untouched.

Usage:
    export-wiki.py --wiki wiki.json --out DIR [--blob-base URL]

    --blob-base  e.g. https://github.com/dazeb/termsprawl/blob/<sha>
                 targets are appended verbatim, including any #L1-L2 anchor.
"""

import argparse
import json
import os
import re
import sys
from urllib.parse import quote

# Titles become filenames. Only "/" is actually unsafe (it would create a
# directory); everything else in these titles is fine in a git filename.
UNSAFE_IN_FILENAME = {"/": "-"}

# A citation into the repository, not a URL: a path with an extension, an
# optional #Lnn or #Lnn-Lnn anchor, and no scheme.
SOURCE_CITATION = re.compile(r"^[A-Za-z0-9_][\w./-]*\.[A-Za-z0-9]+(#L\d+(?:-L\d+)?)?$")


def page_filename(title):
    name = title
    for bad, good in UNSAFE_IN_FILENAME.items():
        name = name.replace(bad, good)
    # Collapse the double spaces a substitution can leave behind.
    return re.sub(r"\s{2,}", " ", name).strip() + ".md"


def wiki_link(title):
    """URL for a wiki page, safe to place in a markdown `](...)` destination.

    A wiki page lives at the title with spaces turned into hyphens. The rest
    must be percent-encoded: several titles contain `&`, `:`, `,` and — worst —
    parentheses, and a raw `)` terminates the markdown link early
    (`(xterm.js)` would end the destination at the first `)`).
    """
    name = page_filename(title)[:-3].replace(" ", "-")
    return quote(name, safe="-_.~")


def flatten(tree, pages_by_id, pages_by_title, out, section=None):
    """Walk the catalog tree into [(section, page)] in reading order."""
    for node in tree:
        title = node.get("title") or node.get("name") or ""
        page = pages_by_id.get(node.get("id")) or pages_by_title.get(title)
        children = node.get("children") or node.get("pages") or []
        if children:
            # A grouping node becomes the section its children sit under.
            flatten(children, pages_by_id, pages_by_title, out, section=title)
        elif page is not None:
            out.append((section, page))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wiki", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--blob-base")
    ap.add_argument(
        "--exclude",
        help="file with one page title per line to leave out (e.g. pages that "
        "cite work which is not committed anywhere yet)",
    )
    args = ap.parse_args()

    with open(args.wiki, encoding="utf-8") as f:
        wiki = json.load(f)

    excluded = set()
    if args.exclude:
        with open(args.exclude, encoding="utf-8") as f:
            excluded = {line.strip() for line in f if line.strip()}

    pages = [p for p in wiki["pages"] if p["title"] not in excluded]
    dropped = len(wiki["pages"]) - len(pages)
    missing = excluded - {p["title"] for p in wiki["pages"]}
    if missing:
        raise SystemExit("--exclude names no such page: %s" % ", ".join(sorted(missing)))
    pages_by_id = {p["id"]: p for p in pages}
    pages_by_title = {p["title"]: p for p in pages}
    ordered = flatten(wiki.get("catalogTree", []), pages_by_id, pages_by_title, [])

    if len(ordered) != len(pages):
        # Fall back to the flat page list for any page the tree did not cover.
        seen = {p["id"] for _, p in ordered}
        for p in pages:
            if p["id"] not in seen:
                ordered.append((None, p))

    os.makedirs(args.out, exist_ok=True)
    # Regeneration must not leave stale pages behind (e.g. a page that has
    # since been excluded), so clear any markdown this script previously wrote.
    for stale in os.listdir(args.out):
        if stale.endswith(".md"):
            os.remove(os.path.join(args.out, stale))

    commit = (wiki.get("context") or {}).get("commitHash") or "unknown"
    rewritten = 0
    citations = set()

    def rewrite(md):
        nonlocal rewritten
        if not args.blob_base:
            return md

        def sub(m):
            nonlocal rewritten
            target = m.group(1)
            if SOURCE_CITATION.match(target):
                rewritten += 1
                citations.add(target.split("#")[0])
                return "](%s/%s)" % (args.blob_base.rstrip("/"), target)
            return m.group(0)

        return re.sub(r"\]\(([^)\s]+)\)", sub, md)

    for _, page in ordered:
        path = os.path.join(args.out, page_filename(page["title"]))
        with open(path, "w", encoding="utf-8") as f:
            f.write(rewrite(page["markdown"]).rstrip() + "\n")

    # _Sidebar.md — sections as headings, pages as links.
    lines = ["### termsprawl", ""]
    current = None
    for section, page in ordered:
        if section != current:
            if current is not None:
                lines.append("")
            if section:
                lines.append("**%s**" % section)
            current = section
        link = wiki_link(page["title"])
        lines.append("- [%s](%s)" % (page["title"], link))
    with open(os.path.join(args.out, "_Sidebar.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    # Home.md — landing page with the two-level contents.
    home = [
        "# termsprawl",
        "",
        "A spatial terminal manager for Linux. Real terminals, editors, and agent",
        "sessions live as draggable nodes on one infinite pan/zoom canvas.",
        "",
        "This wiki documents the codebase architecture, section by section.",
        "",
        "## Contents",
        "",
    ]
    current = None
    for section, page in ordered:
        if section != current:
            if current is not None:
                home.append("")
            if section:
                home.append("### %s" % section)
                home.append("")
            current = section
        home.append("- [%s](%s)" % (page["title"], wiki_link(page["title"])))
    with open(os.path.join(args.out, "Home.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(home) + "\n")

    # _Footer.md — provenance.
    footer = "Generated from `%s` at `%s`." % (
        (wiki.get("context") or {}).get("name", "termsprawl"),
        commit,
    )
    with open(os.path.join(args.out, "_Footer.md"), "w", encoding="utf-8") as f:
        f.write(footer + "\n")

    print("pages written:      %d" % len(ordered))
    if dropped:
        print("pages excluded:     %d (uncommitted work)" % dropped)
    print("files in %s:" % args.out)
    for n in sorted(os.listdir(args.out)):
        print("  " + n)
    if args.blob_base:
        print("source citations rewritten: %d links over %d distinct files"
              % (rewritten, len(citations)))


if __name__ == "__main__":
    sys.exit(main())
