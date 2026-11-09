"""Check local Markdown links, images, HTML src/href attributes and heading anchors."""
from html import unescape
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def prose(text):
    return re.sub(r'^\s*(```|~~~).*?^\s*\1\s*$', '', text, flags=re.M | re.S)


def links(text):
    text = prose(text)
    # shortcut: inline destinations may contain one nested parenthesis pair; extend if documentation needs deeper nesting.
    pattern = r'!?\[[^\]\n]*\]\(\s*(<[^>]+>|(?:[^\s()]|\([^()]*\))+)(?:\s+[^)]*)?\)'
    for match in re.finditer(pattern, text):
        yield match.group(1).strip('<>')
    for match in re.finditer(r'\b(?:src|href)\s*=\s*[\'"]([^\'"]+)[\'"]', text, re.I):
        yield unescape(match.group(1))
    definitions = dict(re.findall(r'^\s*\[([^\]]+)\]:\s*<?([^\s>]+)>?', text, re.M))
    for match in re.finditer(r'!?\[([^\]]+)\]\[([^\]]*)\]', text):
        key = match.group(2) or match.group(1)
        yield definitions.get(key, 'missing-reference:' + key)
    yield from definitions.values()


def anchors(text):
    found = set(re.findall(r'\b(?:id|name)=[\'"]([^\'"]+)[\'"]', text))
    counts = {}
    for heading in re.findall(r'^ {0,3}#{1,6}\s+(.+?)\s*#*$', prose(text), re.M):
        heading = re.sub(r'<[^>]+>', '', unescape(heading)).lower()
        slug = re.sub(r'[^\w\- ]', '', heading).replace(' ', '-')
        number = counts.get(slug, 0)
        found.add(slug + (f'-{number}' if number else ''))
        counts[slug] = number + 1
    return found


def check_link(source, target):
    if target.startswith('missing-reference:'):
        return target
    url = urlsplit(target)
    if url.scheme or url.netloc:
        return None
    destination = (ROOT / unquote(url.path).lstrip('/')) if url.path.startswith('/') else source.parent / unquote(url.path)
    destination = destination.resolve() if url.path else source
    if not destination.exists():
        return 'missing file: ' + target
    if url.fragment and destination.suffix.lower() in {'.md', '.html'}:
        if unquote(url.fragment) not in anchors(destination.read_text(encoding='utf-8')):
            return 'missing anchor: ' + target
    return None


def self_check():
    assert list(links('[a](a.md) ![b](<b c.png>) <img src="d.jpg">')) == ['a.md', 'b c.png', 'd.jpg']
    assert list(links('```md\n[x](missing)\n```')) == []
    assert {'hello-world', 'hello-world-1'} <= anchors('# Hello world\n# Hello world')
    assert check_link(ROOT/'README.md', 'LICENSE') is None
    assert check_link(ROOT/'README.md', '__missing_file__')
    assert list(links('[x][file]\n[file]: LICENSE')) == ['LICENSE', 'LICENSE']
    assert list(links('[x](file(one).md)')) == ['file(one).md']
    assert check_link(ROOT/'README.md', '#__missing_anchor__')


def main():
    self_check()
    checked = 0
    failures = []
    for path in sorted(ROOT.rglob('*.md')):
        if any(part in {'.git', 'build', 'node_modules', '__pycache__'} for part in path.relative_to(ROOT).parts):
            continue
        for target in links(path.read_text(encoding='utf-8')):
            checked += 1
            error = check_link(path, target)
            if error:
                failures.append(f'{path.relative_to(ROOT).as_posix()}: {error}')
    for failure in failures:
        print(failure)
    print(f'{"FAIL" if failures else "PASS"}: {checked} links checked; {len(failures)} broken local links')
    return bool(failures)


if __name__ == '__main__':
    sys.exit(main())
