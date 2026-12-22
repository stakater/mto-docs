"""Merge sub-operator docs into the mto-docs content tree and nav.

Driven by merge.yaml. Runs after the mkdocs config-combine step and before
`mkdocs build`. See docs/superpowers/specs/2026-07-03-merge-sub-operator-docs-design.md.
"""
import argparse
import fnmatch
import posixpath
import re
import shutil
import sys
import yaml
from pathlib import Path

import reorder_api_reference

_WILDCARD = set("*?[]")


def slugify(title):
    s = re.sub(r"[^a-z0-9]+", "-", title.lower())
    return s.strip("-")


def prettify(name):
    """Fallback folder title when the sub-operator's nav has no name for it."""
    return " ".join(w.capitalize() for w in re.split(r"[-_\s]+", name) if w)


def glob_base(pattern):
    parts = pattern.split("/")
    base = []
    for p in parts:
        if any(c in _WILDCARD for c in p):
            break
        base.append(p)
    if len(base) == len(parts):   # no wildcard -> drop the file component
        base = base[:-1]
    return "/".join(base)


def strip_base(rel, base):
    if not base:
        return rel
    prefix = base + "/"
    if not rel.startswith(prefix):
        raise ValueError(f"{rel!r} not under base {base!r}")
    return rel[len(prefix):]


def compute_dest(remainder, into, slug, flatten=False, product_first=False):
    if product_first:   # product namespace leads: <slug>/<into>/<remainder>
        return "/".join(p for p in (slug, into, remainder) if p)
    if flatten:   # keep slug (namespacing), drop sub-dirs: into/<slug>/<basename>
        return "/".join(p for p in (into, slug, remainder.rsplit("/", 1)[-1]) if p)
    return "/".join(p for p in (into, slug, remainder) if p)


def _excluded(rel, patterns):
    name = rel.rsplit("/", 1)[-1]
    for ex in patterns:
        if fnmatch.fnmatch(rel, ex) or fnmatch.fnmatch(name, ex.replace("**/", "")):
            return True
    return False


def find_matches(docs_dir, pattern, exclude):
    glob_pat = pattern + "/*" if pattern.endswith("**") else pattern
    results = []
    for p in docs_dir.glob(glob_pat):
        if not p.is_file():
            continue
        rel = p.relative_to(docs_dir).as_posix()
        if _excluded(rel, exclude or []):
            continue
        results.append(rel)
    return sorted(results)


def build_nav_tree(entries, folder_titles=None):
    """Build a nested nav list from (remainder, dest, src) entries.

    Folder node labels come from `folder_titles` (source-folder-path -> title,
    taken from the sub-operator's own nav) when available, else `prettify`.
    """
    folder_titles = folder_titles or {}
    root = {}
    src_of = {}   # remainder-prefix -> source folder path (to look up its title)
    for remainder, dest, src in sorted(entries):
        parts = remainder.split("/")
        src_parts = src.split("/")
        base_len = len(src_parts) - len(parts)   # leading src comps stripped in remainder
        node = root
        for i, folder in enumerate(parts[:-1]):
            src_of["/".join(parts[:i + 1])] = "/".join(src_parts[:base_len + i + 1])
            existing = node.get(folder)
            if existing is not None and not isinstance(existing, dict):
                raise ValueError(
                    f"nav conflict: {'/'.join(parts[:i + 1])!r} is used as both a file and a folder"
                )
            node = node.setdefault(folder, {})
        leaf = parts[-1]
        if leaf in node:
            if isinstance(node[leaf], dict):
                raise ValueError(
                    f"nav conflict: {remainder!r} is used as both a file and a folder"
                )
            raise ValueError(f"duplicate nav entry for remainder {remainder!r}")
        node[leaf] = dest
    return _to_nav(root, "", src_of, folder_titles)


def _to_nav(node, prefix, src_of, folder_titles):
    out = []
    for key, val in node.items():
        if isinstance(val, dict):
            child_prefix = f"{prefix}/{key}" if prefix else key
            title = folder_titles.get(src_of.get(child_prefix, "")) or prettify(key)
            out.append({title: _to_nav(val, child_prefix, src_of, folder_titles)})
        else:
            out.append(val)
    return out


def _collect_files(items):
    """All file-path strings reachable under a nav item list."""
    out = []
    for item in items:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            for val in item.values():
                if isinstance(val, list):
                    out.extend(_collect_files(val))
                elif isinstance(val, str):
                    out.append(val)
    return out


def nav_folder_titles(nav):
    """Map source folder path -> title, derived from a sub-operator's own nav.

    Each titled section is mapped to the common directory of the files beneath
    it, so e.g. a section 'API Reference' over reference/api/*.md yields
    {'reference/api': 'API Reference'}.
    """
    titles = {}

    def walk(items):
        for item in items:
            if isinstance(item, dict):
                for title, val in item.items():
                    if not isinstance(val, list):
                        continue
                    # recurse first so a deeper (more specific) section claims the
                    # folder; a broad ancestor then won't override it (setdefault)
                    walk(val)
                    files = _collect_files(val)
                    if files:
                        common = (posixpath.dirname(files[0]) if len(files) == 1
                                  else posixpath.commonpath(files))
                        if common:
                            titles.setdefault(common, title)

    walk(nav)
    return titles


def read_folder_titles(repo):
    """Read a sub-operator repo's own nav and return source-folder -> title."""
    for candidate in ("theme_override/mkdocs.yml", "mkdocs.yml"):
        path = repo / candidate
        if not path.is_file():
            continue
        try:
            nav = read_nav(path.read_text(encoding="utf-8"))
        except (ValueError, KeyError, TypeError):
            continue
        if nav:
            return nav_folder_titles(nav)
    return {}


def read_source_order(repo):
    """Ordered source file paths from the sub-operator's own nav, so merged
    sub-sections keep the operator's intended page order instead of alphabetical.
    Files absent from the sub-op nav are ranked last (see run)."""
    for candidate in ("theme_override/mkdocs.yml", "mkdocs.yml"):
        path = repo / candidate
        if not path.is_file():
            continue
        try:
            nav = read_nav(path.read_text(encoding="utf-8"))
        except (ValueError, KeyError, TypeError):
            continue
        if nav:
            return _collect_files(nav)
    return []


def _list_sections(nav, path=()):
    """(path, items) for every nav section whose value is a list, depth first.
    `path` is the tuple of titles from the nav root down to the section."""
    for item in nav:
        if isinstance(item, dict):
            for key, val in item.items():
                if isinstance(val, list):
                    yield path + (key,), val
                    yield from _list_sections(val, path + (key,))


def find_section(nav, ref):
    """The item list of the nav section that `ref` names, or None.

    `ref` is a title, which must name exactly one section in the nav, or a
    list of titles: the full path from the nav root, e.g. ["Templates", "v2"].
    A title that names several sections raises ValueError, because the first
    match is not always the section the caller means.
    """
    if isinstance(ref, list):
        return next((items for path, items in _list_sections(nav)
                     if path == tuple(ref)), None)
    matches = [(path, items) for path, items in _list_sections(nav)
               if path[-1] == ref]
    if len(matches) > 1:
        paths = "; ".join(" > ".join(path) for path, _ in matches)
        raise ValueError(
            f"nav section {ref!r} is ambiguous, it matches: {paths}. "
            f"In merge.yaml, give its full path as a list of titles from the nav root.")
    return matches[0][1] if matches else None


def _ref_label(ref):
    """A section ref for messages: a path reads as 'Templates > v2'."""
    return " > ".join(ref) if isinstance(ref, list) else ref


def insert_subtree(nav, under, title, subtree):
    section = find_section(nav, under)
    if section is None:
        raise KeyError(f"menu section {_ref_label(under)!r} not found in nav")
    for item in section:
        if isinstance(item, dict) and title in item and isinstance(item[title], list):
            item[title].extend(subtree)
            return
    section.append({title: subtree})


def insert_leaves(nav, under, leaves):
    """Append leaf nav entries directly into the `under` section (flatten mode).

    No operator wrapper folder: each leaf (a bare dest string or a {title: dest}
    dict) becomes a direct child of the target section.
    """
    section = find_section(nav, under)
    if section is None:
        raise KeyError(f"menu section {_ref_label(under)!r} not found in nav")
    section.extend(leaves)


def product_subsections(ordered_unders):
    """Nav nodes for a product's sub-sections. Each (under, dests) becomes a
    folder {under: [dests]}, or a single clickable leaf {under: dest} when the
    sub-section holds exactly one page."""
    nodes = []
    for under, dests in ordered_unders:
        nodes.append({under: dests[0]} if len(dests) == 1 else {under: list(dests)})
    return nodes


def fill_placeholder(nav, section, nodes):
    """Fill the `section` placeholder with sub-section nodes. A `{name: []}`
    slot declared in the placeholder takes the node of that name in place;
    other nodes are appended. Other declared entries are mto-docs' own and keep
    their position. A slot left empty is an error (likely a typo)."""
    sec = find_section(nav, section)
    if sec is None:
        raise KeyError(f"placeholder section {_ref_label(section)!r} not found in nav")
    slots = {k: item for item in sec if isinstance(item, dict)
             for k, v in item.items() if v == []}
    for node in nodes:
        (name, value), = node.items()
        if name in slots:
            slots.pop(name)[name] = value
        else:
            sec.append(node)
    if slots:
        raise ValueError(f"unfilled slot(s) {sorted(slots)} in placeholder {_ref_label(section)!r}")


def _set_single_leaf(nav, under, path, label=None):
    """Ensure one leaf for `path` in `under`: bare (title from H1) or {label:
    path}. Relabels an existing leaf, else prepends one."""
    section = find_section(nav, under)
    if section is None:
        raise KeyError(f"menu section {_ref_label(under)!r} not found in nav")
    entry = {label: path} if label else path
    for i, item in enumerate(section):
        if _leaf_path(item) == path:
            section[i] = entry
            return
    section.insert(0, entry)


def _leaf_path(item):
    """The dest a direct-child nav leaf points at (bare string or single-key
    dict), else None for a folder or multi-key node."""
    if isinstance(item, str):
        return item
    if isinstance(item, dict) and len(item) == 1:
        (val,) = item.values()
        if isinstance(val, str):
            return val
    return None


def find_base_leaf(section, base, exclude):
    """A direct-child leaf in `section` whose file basename is `base` and whose
    path isn't in `exclude` -- i.e. mto-docs' own page, not a merged one."""
    for item in section or []:
        path = _leaf_path(item)
        if path and path not in exclude and path.rsplit("/", 1)[-1] == base:
            return path
    return None


def apply_group(nav, group):
    """Regroup duplicate pages under a shared folder with per-source labels.

    A group declares a `title` folder under an existing `under` section and the
    `items` (each a content-relative `page` + optional `title` label) to gather
    into it. Standalone leaves for those pages are removed from the section and
    replaced, in the slot of the first one, by the folder. Combines a merged
    page with MTO's own since both are just final dest paths.
    """
    under, title, items = group["under"], group["title"], group["items"]
    section = find_section(nav, under)
    if section is None:
        raise KeyError(f"menu section {_ref_label(under)!r} not found in nav")
    pages = {it["page"] for it in items}
    folder = {title: [{it["title"]: it["page"]} if it.get("title") else it["page"]
                      for it in items]}
    new_section, placed = [], False
    for item in section:
        if _leaf_path(item) in pages:
            if not placed:
                new_section.append(folder)
                placed = True
            continue   # drop the standalone leaf (folded into the group)
        new_section.append(item)
    if not placed:
        new_section.append(folder)
    section[:] = new_section


def reshape_api_page(text):
    """Kinds above their own types, no `Resource Types` wrapper — applied to
    every source of a concatenated page, mto-docs' own and each sub-operator's,
    so the one page reads the same the whole way down. Sub-operator repos have
    no such step of their own, and their published sites keep whatever order
    crd-ref-docs gave them; this only shapes the copy merged in here. A page
    that is not crd-ref-docs output has no group-version headings and comes back
    unchanged."""
    return reorder_api_reference.reorder_text(text)


def concat_source(content_dir, into):
    """Where mto-docs' own half of a concatenated page lives: `api.md` is built
    from `api.src.md`. The two must stay separate — `into` is overwritten on
    every merge, so reading mto's own content back out of it would demote and
    re-wrap the whole page one level deeper each run."""
    path = Path(content_dir) / into
    return path.with_name(f"{path.stem}.src{path.suffix}")


def apply_concat(nav, targets, content_dir, op_ctx, site_title):
    """Concatenate several source pages into one per `into` target. mto-docs'
    own `<into>.src.md` is the first `## site_title` section; each contributing
    operator adds a `## heading` section sourced from its clone and
    link-rewritten. Every source's own headings are demoted one level so the
    in-page TOC lists the sections. One `{as: into}` leaf is set under `under`.
    `into` itself is pure output: regenerated from scratch here, gitignored."""
    content_dir = Path(content_dir)
    for into, spec in targets.items():
        blocks, page_title = [], None
        self_path = content_dir / into
        src_path = concat_source(content_dir, into)
        if src_path.is_file():
            raw = reshape_api_page(src_path.read_text(encoding="utf-8"))
            page_title, body = split_h1(raw)
            blocks.append(f"## {site_title}\n\n{shift_headings(body, 1).strip()}\n")
        elif self_path.is_file():
            raise ValueError(
                f"concat target {into!r} exists but {src_path.name!r} does not: "
                f"mto-docs' own half of the page belongs in {src_path.name!r} "
                f"({into} is generated). Rename it, or delete it if it is "
                f"output from an earlier merge.")
        for heading, op_title, frm in spec["sections"]:
            ctx = op_ctx[op_title]
            raw = (ctx["docs"] / frm).read_text(encoding="utf-8")
            raw, _ = rewrite_links(raw, frm, into, ctx["op_map"],
                                   ctx["live_url"], ctx["style"])
            body = shift_headings(split_h1(reshape_api_page(raw))[1], 1).strip()
            blocks.append(f"## {heading}\n\n{body}\n")
        if page_title is None:
            page_title = read_h1(src_path) or prettify(Path(into).stem)
        self_path.parent.mkdir(parents=True, exist_ok=True)
        self_path.write_text(f"# {page_title}\n\n" + "\n".join(blocks), encoding="utf-8")
        _set_single_leaf(nav, spec["under"], into, spec.get("as"))


def _nav_bounds(text):
    lines = text.splitlines(keepends=True)
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^nav\s*:", line):
            start = i
            break
    if start is None:
        raise ValueError("no top-level 'nav:' block found in mkdocs.yml")
    end = len(lines)
    for j in range(start + 1, len(lines)):
        line = lines[j]
        if line.strip() == "":
            continue
        # Indented lines and column-0 list items ("- ...", as PyYAML emits
        # sequences under a mapping key) belong to the nav block. The block
        # ends only at the next top-level mapping key.
        if line[0].isspace() or line[0] == "-":
            continue
        end = j
        break
    return lines, start, end


def read_nav(text):
    lines, start, end = _nav_bounds(text)
    block = "".join(lines[start:end])
    return yaml.safe_load(block)["nav"]


def write_nav(text, nav):
    lines, start, end = _nav_bounds(text)
    block = yaml.safe_dump({"nav": nav}, sort_keys=False, allow_unicode=True,
                           default_flow_style=False)
    # Indent all lines except the first (nav:) with 2 spaces to match mkdocs.yml style
    block_lines = block.split('\n')
    indented = [block_lines[0]]
    for line in block_lines[1:]:
        if line:  # Don't indent empty lines
            indented.append('  ' + line)
        else:
            indented.append(line)
    block = '\n'.join(indented)
    if not block.endswith("\n"):
        block += "\n"
    return "".join(lines[:start]) + block + "".join(lines[end:])


def insert_extra_list(text, key, values):
    """Add `key: [values]` under the top-level `extra:` mapping in mkdocs.yml text.

    Text-level insertion for the same reason the nav is edited that way: the file
    carries `!!python/name:` tags that a safe_load round-trip would drop. When the
    file has no top-level `extra:` block, one is appended.
    """
    if not values:
        return text
    block = yaml.safe_dump({key: values}, sort_keys=False, allow_unicode=True,
                           default_flow_style=False)
    body = "".join(f"  {line}\n" for line in block.splitlines())
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if re.match(r"^extra\s*:\s*$", line):
            for j in range(i + 1, len(lines)):
                if not lines[j][0].isspace():
                    break
                if re.match(rf"^  {re.escape(key)}\s*:", lines[j]):
                    raise ValueError(f"extra.{key} already present in {lines[j].strip()!r}")
            return "".join(lines[:i + 1]) + body + "".join(lines[i + 1:])
    if text and not text.endswith("\n"):
        text += "\n"
    return text + "extra:\n" + body


def load_config(path):
    data = yaml.safe_load(Path(path).read_text())
    operators = []
    for raw in data["operators"]:
        section = raw.get("section")
        if section is not None and not (
                isinstance(section, str)
                or (isinstance(section, list) and section
                    and all(isinstance(t, str) for t in section))):
            raise ValueError(
                f"{raw.get('title')!r}: section must be a title or a non-empty "
                f"list of titles, got {section!r}")
        operators.append({
            "title": raw["title"],
            "section": section or raw["title"],
            "product_first": bool(section),
            "repo": raw["repo"],
            "branch": raw.get("branch") or "",   # empty -> repo default branch
            "slug": raw.get("slug") or slugify(raw["title"]),
            "docs_dir": raw.get("docs_dir", "content"),
            "exclude": raw.get("exclude") or [],
            "live_url": raw.get("live_url"),
            "live_url_style": raw.get("live_url_style", "directory"),
            "mappings": raw["mappings"],
            "link_overrides": raw.get("link_overrides") or {},
        })
    return operators


def mkdocs_docs_dir(mkdocs_path):
    """docs_dir declared in mkdocs.yml, resolved like mkdocs does (default `docs`)."""
    mo = re.search(r"^docs_dir:\s*['\"]?([^'\"\s#]+)", Path(mkdocs_path).read_text(), re.M)
    return Path(mkdocs_path).parent / (mo.group(1) if mo else "docs")


def read_h1(path):
    """First level-1 heading text in a markdown file, else None."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return None
    for line, in_code in _md_lines(text):
        if in_code:
            continue
        mo = re.match(r"#\s+(.+?)\s*#*\s*$", line.strip())
        if mo:
            return mo.group(1).strip()
    return None


def _md_lines(text):
    """(line, in_code) for each line, tracking ``` / ~~~ fenced code blocks so
    that `#` inside a code sample is never mistaken for a heading."""
    fence, out = None, []
    for line in text.splitlines():
        marker = None
        mo = re.match(r"(`{3,}|~{3,})", line.strip())
        if mo:
            marker = mo.group(1)[0]
        if fence:
            out.append((line, True))
            if marker == fence:
                fence = None
        elif marker:
            fence = marker
            out.append((line, True))
        else:
            out.append((line, False))
    return out


def split_h1(text):
    """Return (first-H1-text or None, body with that H1 line removed)."""
    h1, out, removed = None, [], False
    for line, in_code in _md_lines(text):
        if not in_code and not removed:
            mo = re.match(r"#\s+(.*\S)\s*$", line)
            if mo:
                h1, removed = mo.group(1).strip(), True
                continue
        out.append(line)
    return h1, "\n".join(out)


def shift_headings(text, by):
    """Demote ATX headings by `by` levels (capped at 6), skipping code fences."""
    out = []
    for line, in_code in _md_lines(text):
        if not in_code:
            mo = re.match(r"(#{1,6})(\s)", line)
            if mo:
                level = min(len(mo.group(1)) + by, 6)
                line = "#" * level + line[len(mo.group(1)):]
        out.append(line)
    return "\n".join(out)


def build_duplicate_groups(nav, flat_pages, content_dir, site_title):
    """Describe folders that gather pages colliding by basename across sources.

    `flat_pages` is (under, dest, source_title) for each flattened, untitled
    page. Any basename appearing under the same section in >=2 sources (the
    operators here plus mto-docs' own matching nav leaf) yields a group: a folder
    titled by the page's H1 with one labelled leaf per source. Fully derived --
    no per-duplicate configuration.
    """
    by_key, order = {}, []
    for under, dest, source in flat_pages:
        key = (under, dest.rsplit("/", 1)[-1])
        if key not in by_key:
            by_key[key] = []
            order.append(key)
        by_key[key].append((source, dest))

    groups = []
    for under, base in order:
        members = by_key[(under, base)]
        section = find_section(nav, under)
        merged = {d for _, d in members}
        own = find_base_leaf(section, base, merged) if section is not None else None
        entries = ([(site_title, own)] if own else []) + members
        if len(entries) < 2:
            continue   # not actually a duplicate; leave it as a flat leaf
        stem = base[:-3] if base.endswith(".md") else base
        title = read_h1(Path(content_dir) / entries[0][1]) or prettify(stem)
        groups.append({"under": under, "title": title,
                       "items": [{"title": t, "page": p} for t, p in entries]})
    return groups


_INLINE_LINK_RE = re.compile(r"(!?\[[^\]]*\]\()([^)]+)(\))")
_REF_LINK_RE = re.compile(r"(?m)^([ \t]*\[[^\]]+\]:[ \t]+)(\S+)(.*)$")


def _split_url_title(target):
    """Split a link target into (url, title) where title includes its quotes."""
    s = target.strip()
    title = ""
    mo = re.match(r'^(.*?)(\s+(?:"[^"]*"|\'[^\']*\'))\s*$', s)
    if mo:
        s, title = mo.group(1).strip(), mo.group(2).strip()
    if s.startswith("<") and s.endswith(">"):
        s = s[1:-1]
    return s, title


def _to_live_url(path, live_url, style):
    """Map a source-relative path to a URL on the operator's published site."""
    base = live_url if live_url.endswith("/") else live_url + "/"
    if path.endswith(".md"):
        stem = path[:-3]
        if style == "html":
            suffix = stem + ".html"
        elif stem == "index":
            suffix = ""
        elif stem.endswith("/index"):
            suffix = stem[: -len("index")]   # keep the trailing slash
        else:
            suffix = stem + "/"
        return base + suffix
    return base + path   # assets keep their path


class _OverrideTarget(str):
    """An op_map destination from link_overrides: a stand-in page that does not
    carry the source page's anchors, so links to it drop their fragment."""


def _rewrite_url(url, src_dir, dest_dir, mapping, live_url, style, external):
    """Whitelisted target -> local relative link; otherwise -> live_url fallback."""
    if not url or url[0] in "#/" or "://" in url or url.startswith("mailto:"):
        return url
    mo = re.match(r"^([^#?]*)([#?].*)?$", url)
    path_part, frag = mo.group(1), mo.group(2) or ""
    if not path_part:
        return url
    resolved = posixpath.normpath(posixpath.join(src_dir, path_part))
    if resolved in mapping:
        target = mapping[resolved]
        if isinstance(target, _OverrideTarget):
            frag = ""
        return posixpath.relpath(target, dest_dir or ".") + frag
    # not whitelisted: fall back to the operator's live docs, if configured
    if live_url and not resolved.startswith(".."):
        external.append(resolved)
        return _to_live_url(resolved, live_url, style) + frag
    return url


def rewrite_links(text, src_rel, dest_rel, mapping, live_url=None,
                  live_url_style="directory"):
    """Rewrite links in a moved markdown file.

    Whitelisted targets (files copied by the merge, present in `mapping`) become
    local relative links. Any other relative link falls back to `live_url` (the
    operator's published docs) when provided, else is left unchanged. Anchors are
    preserved, except on links to a link_overrides stand-in page. Returns (new_text, externalized) where `externalized` lists the
    source paths that were pointed at the live site.
    """
    src_dir = posixpath.dirname(src_rel)
    dest_dir = posixpath.dirname(dest_rel)
    external = []

    def _inline(m):
        url, title = _split_url_title(m.group(2))
        new = _rewrite_url(url, src_dir, dest_dir, mapping, live_url, live_url_style, external)
        if new == url:
            return m.group(0)
        return m.group(1) + new + (" " + title if title else "") + m.group(3)

    def _ref(m):
        new = _rewrite_url(m.group(2), src_dir, dest_dir, mapping, live_url, live_url_style, external)
        return m.group(1) + new + m.group(3)

    text = _INLINE_LINK_RE.sub(_inline, text)
    text = _REF_LINK_RE.sub(_ref, text)
    return text, external


def validate_mapping(mapping):
    """Reject `label` combinations that cannot render as an operator header."""
    if not mapping.get("label"):
        return
    where = mapping.get("from")
    if not mapping.get("flatten"):
        raise ValueError(f"label requires flatten: true (mapping from {where!r})")
    if mapping.get("title"):
        raise ValueError(f"label and title are mutually exclusive (mapping from {where!r})")
    if not mapping.get("under"):
        raise ValueError(f"label requires under (mapping from {where!r})")


def run(operators, content_dir, mkdocs_path, repo_overrides=None, site_title=None):
    content_dir = Path(content_dir)
    overrides = repo_overrides or {}
    text = Path(mkdocs_path).read_text()
    nav = read_nav(text)
    seen = {}
    flat_pages = []   # (under, dest, source_title) for flattened untitled pages
    op_ctx = {}       # op title -> {docs, op_map, live_url, style} for the concat pass
    nav_labels = []   # operator titles emitted as nav labels, in first-seen order
    concat_targets = {}   # into -> {"under", "as", "sections":[(heading,op,from)]}

    for op in operators:
        repo = Path(overrides.get(op["slug"], op["repo"]))
        docs = repo / op["docs_dir"]
        if not docs.is_dir():
            raise FileNotFoundError(f"docs dir not found: {docs}")

        folder_titles = read_folder_titles(repo)   # from the sub-op's own nav
        under_entries = {}
        # (under, kind, payload) for flatten mappings, in mapping order.
        # kind "leaf" -> a direct child of the section; kind "group" -> the
        # operator-titled section the theme renders as a label header.
        flat_inserts = []
        op_map = {}       # source-relative path -> content-relative destination
        md_files = []     # (src_rel, dest_rel) of copied markdown, for link rewriting
        sub_pages = []    # [(under, [dest,...])] preserving mapping order (product-first)
        sub_index = {}    # under -> index into sub_pages
        # product-first: the operator owns an (empty) placeholder section in the
        # nav that its sub-sections fill. Routing comes from an explicit signal
        # (load_config sets product_first only when `section` is declared), not
        # from nav content, so a missing placeholder still fails fast in
        # fill_placeholder. Legacy operators keep the flatten/label/wrapper path.
        product_first = op.get("product_first", bool(op.get("section")))
        for mapping in op["mappings"]:
            validate_mapping(mapping)
            matches = find_matches(docs, mapping["from"], op["exclude"])
            if not matches:
                raise ValueError(f"{mapping['from']!r} matched no files in {docs}")
            if mapping.get("concat_into"):
                into = mapping["concat_into"]
                tgt = concat_targets.setdefault(into, {"under": None, "as": None,
                                                       "sections": []})
                for key in ("under", "as"):
                    val = mapping.get(key)
                    if val is not None:
                        if tgt[key] is not None and tgt[key] != val:
                            raise ValueError(
                                f"concat_into {into!r}: conflicting {key} "
                                f"{_ref_label(tgt[key])!r} vs {_ref_label(val)!r}")
                        tgt[key] = val
                for rel in matches:
                    tgt["sections"].append((mapping["heading"], op["title"], rel))
                continue
            base = glob_base(mapping["from"])
            flatten = mapping.get("flatten", False)
            mapping_dests = []   # dests of copied .md in this mapping (nav order)
            for rel in matches:
                remainder = strip_base(rel, base)
                dest_rel = compute_dest(remainder, mapping["into"], op["slug"], flatten,
                                        product_first=product_first)
                if dest_rel in seen:
                    raise ValueError(f"destination collision: {dest_rel}")
                seen[dest_rel] = True
                op_map[rel] = dest_rel
                dest = content_dir / dest_rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(docs / rel, dest)
                # only markdown pages become nav entries; assets are copied only
                if rel.endswith(".md"):
                    md_files.append((rel, dest_rel))
                    if mapping.get("under") and product_first:
                        under = mapping["under"]
                        if under not in sub_index:
                            sub_index[under] = len(sub_pages)
                            sub_pages.append((under, []))
                        sub_pages[sub_index[under]][1].append((dest_rel, rel))
                    elif mapping.get("under"):
                        if flatten:
                            mapping_dests.append(dest_rel)
                        else:
                            under_entries.setdefault(mapping["under"], []).append((remainder, dest_rel, rel))
            # flatten: merge as direct leaves under the section (no op wrapper).
            # A `title` renames a single-file mapping; with several files it names
            # a folder holding them, else each page keeps its own H1 as the label.
            # `label` instead groups the pages under the operator's own title,
            # which the theme renders as a plain header (see extra.nav_labels).
            if flatten and mapping_dests:
                title = mapping.get("title")
                if mapping.get("label"):
                    flat_inserts.append((mapping["under"], "group", mapping_dests))
                    if op["title"] not in nav_labels:
                        nav_labels.append(op["title"])
                elif title and len(mapping_dests) == 1:
                    flat_inserts.append((mapping["under"], "leaf", {title: mapping_dests[0]}))
                elif title:
                    flat_inserts.append((mapping["under"], "leaf", {title: mapping_dests}))
                else:
                    flat_inserts.extend((mapping["under"], "leaf", d) for d in mapping_dests)
                    # untitled flat pages are candidates for duplicate auto-grouping
                    flat_pages.extend((mapping["under"], d, op["title"]) for d in mapping_dests)

        # link_overrides: an mto-docs page stands in for a source page that is
        # not merged; a merged page wins
        for src, target in op.get("link_overrides", {}).items():
            src = posixpath.normpath(src)
            if not (docs / src).is_file():
                raise FileNotFoundError(
                    f"{op['title']}: link_overrides source not found: {src}")
            if not (content_dir / target).is_file():
                raise FileNotFoundError(
                    f"{op['title']}: link_overrides target not found: {target}")
            op_map.setdefault(src, _OverrideTarget(target))

        # rewrite links now that all destinations are known: whitelisted targets
        # become local, everything else falls back to the operator's live docs
        live_url = op.get("live_url")
        style = op.get("live_url_style", "directory")
        externalized = []
        for src_rel, dest_rel in md_files:
            dest = content_dir / dest_rel
            original = dest.read_text(encoding="utf-8")
            updated, ext = rewrite_links(original, src_rel, dest_rel, op_map, live_url, style)
            externalized.extend(ext)
            if updated != original:
                dest.write_text(updated, encoding="utf-8")
        if externalized:
            print(f">> {op['title']}: {len(externalized)} link(s) point to live docs "
                  f"({live_url}); distinct targets:")
            for target in sorted(set(externalized)):
                print(f"     {target}")

        op_ctx[op["title"]] = {"docs": docs, "op_map": op_map,
                               "live_url": live_url, "style": style}

        if product_first:
            # order each sub-section by the sub-operator's own nav; pages absent
            # from it rank last, then fall back to alphabetical (by dest)
            rank = {src: i for i, src in enumerate(read_source_order(repo))}
            ordered = []
            for under, pairs in sub_pages:
                pairs.sort(key=lambda p: (rank.get(p[1], len(rank)), p[0]))
                ordered.append((under, [dest for dest, _ in pairs]))
            fill_placeholder(nav, op["section"], product_subsections(ordered))

        for under, entries in under_entries.items():
            insert_subtree(nav, under, op["title"], build_nav_tree(entries, folder_titles))
        for under, kind, payload in flat_inserts:
            if kind == "group":
                insert_subtree(nav, under, op["title"], payload)
            else:
                insert_leaves(nav, under, [payload])

    # post-merge: auto-fold pages that collide by basename across sources into a
    # per-page folder with per-source labels (e.g. ArgoCD -> {MTO, Hibernation})
    if site_title is None:
        mo = re.search(r"(?m)^site_name:\s*(.+?)\s*$", text)
        site_title = mo.group(1).strip().strip("\"'") if mo else "Multi-Tenant Operator"
    for group in build_duplicate_groups(nav, flat_pages, content_dir, site_title):
        apply_group(nav, group)

    apply_concat(nav, concat_targets, content_dir, op_ctx, site_title)

    out = write_nav(text, nav)
    out = insert_extra_list(out, "nav_labels", nav_labels)
    Path(mkdocs_path).write_text(out)


def parse_repo_overrides(pairs):
    out = {}
    for pair in pairs:
        slug, _, path = pair.partition("=")
        if not slug or not path:
            raise ValueError(f"--set-repo expects slug=path, got {pair!r}")
        out[slug] = path
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Merge sub-operator docs into mto-docs.")
    ap.add_argument("--config", default="merge.yaml")
    ap.add_argument("--content-dir", help="default: docs_dir from --mkdocs")
    ap.add_argument("--mkdocs", default="mkdocs.yml")
    ap.add_argument("--set-repo", action="append", default=[], metavar="slug=path")
    args = ap.parse_args(argv)
    operators = load_config(args.config)
    site_title = (yaml.safe_load(Path(args.config).read_text()) or {}).get("site_title")
    overrides = parse_repo_overrides(args.set_repo)
    content_dir = args.content_dir or mkdocs_docs_dir(args.mkdocs)
    run(operators, content_dir, args.mkdocs, overrides, site_title=site_title)
    return 0


if __name__ == "__main__":
    sys.exit(main())
