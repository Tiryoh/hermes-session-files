import os, re, stat, shutil, tempfile, logging
from pathlib import Path
from hermes_constants import get_hermes_home


def valid(s):
    return re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,159}', s or '')


def stage(home, sid):
    return home/'cache'/'scratch'/('outgoing-'+sid)


def prepare(session_id='', **kw):
    if valid(session_id):
        d = stage(Path(get_hermes_home()).resolve(), session_id)
        return {'context': f'Only for new agent-generated files intended for delivery: generate final standalone files directly in {d}/ (create as needed, unique simple filenames). Never stage existing files, incoming attachments or intermediates. In the final reply reference each generated file on its own line using MEDIA:absolute_path or ::preview{{file="absolute_path"}} for inline HTML. Respect explicit user destinations.'}


def archive(src, folder):
    folder.parent.mkdir(mode=0o700, exist_ok=True)
    if folder.parent.is_symlink():
        raise ValueError('unsafe parent')
    folder.mkdir(mode=0o700, exist_ok=True)
    if folder.is_symlink():
        raise ValueError('unsafe directory')
    with os.fdopen(os.open(src, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError('not a standalone file')
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
            try:
                shutil.copyfileobj(f, tmp)
                tmp.flush()
                os.fsync(tmp.fileno())
                for i in range(10000):
                    target = folder/(src.name if not i else f'{src.stem}-{i+1}{src.suffix}')
                    try:
                        os.link(tmp.name, target)
                        return target
                    except FileExistsError:
                        continue
                raise ValueError('too many versions')
            finally:
                os.unlink(tmp.name)


def save(home, sid, text):
    if not valid(sid):
        return None
    root = stage(home, sid)
    if not root.is_dir() or root.resolve() != root:
        return None
    lines = text.splitlines(keepends=True)
    fence = None
    saved = {}
    errors = False
    for i, line in enumerate(lines):
        if fence:
            if re.fullmatch(re.escape(fence[0])+'{'+str(len(fence))+',}',line.strip()):
                fence = None
            continue
        start = re.match(r'\s*(`{3,}|~{3,})',line)
        if start:
            fence = start[1]
            continue
        m = re.fullmatch(r' {0,3}(?:MEDIA: *([^\r\n]+?)|::preview\{file="([^"]+)"\})\s*',line)
        if not m:
            continue
        raw = m[1] or m[2]
        p = Path(raw)
        if p.parent != root or p.name.startswith('.') or p.is_symlink():
            continue
        try:
            if p not in saved:
                saved[p] = archive(p, home/'session-files'/sid)
            lines[i] = line.replace(raw, str(saved[p]), 1)
        except (OSError, ValueError):
            logging.getLogger(__name__).warning('session-files: archive failed', exc_info=True)
            errors = True
    if errors:
        lines.append('\n\n※ 一部の成果物を保存できませんでした。一時ファイルの参照が残っています。')
    return ''.join(lines) if saved or errors else None


def finish(response_text='', session_id='', **kw):
    return save(Path(get_hermes_home()).resolve(), session_id, response_text)


def register(ctx):
    ctx.register_hook('pre_llm_call', prepare)
    ctx.register_hook('transform_llm_output', finish)
