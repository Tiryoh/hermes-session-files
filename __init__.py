import os, re, stat, shutil, secrets, logging
from contextlib import ExitStack, contextmanager
from pathlib import Path
from hermes_constants import get_hermes_home


def valid(s):
    return re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,159}', s or '')


def stage(home, sid):
    return home/'cache'/'scratch'/('outgoing-'+sid)


def prepare(session_id='', **kw):
    if valid(session_id):
        d = stage(Path(get_hermes_home()).absolute(), session_id)
        return {'context': f'Only for new agent-generated files intended for delivery: generate final standalone files directly in {d}/ (create as needed, unique simple filenames). Never stage existing files, incoming attachments or intermediates. In the final reply reference each generated file on its own line using MEDIA:absolute_path or ::preview{{file="absolute_path"}} for inline HTML. Respect explicit user destinations.'}


@contextmanager
def directory(path, *, parent=None, create=False):
    # Pin each component before opening the next, including home ancestors.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        for part in path.parts:
            if part == '..':
                raise ValueError('unsafe parent')
            if create:
                try:
                    os.mkdir(part, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
            parent = os.open(part, flags, dir_fd=parent)
            stack.callback(os.close, parent)
        yield parent


def publish(source, src, dest):
    tmp = '.tmp-' + secrets.token_hex(16)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(tmp, flags, 0o600, dir_fd=dest)
    try:
        with os.fdopen(fd, 'wb') as output:
            shutil.copyfileobj(source, output)
            output.flush()
            os.fsync(output.fileno())
        for i in range(10000):
            name = src.name if not i else f'{src.stem}-{i+1}{src.suffix}'
            try:
                os.link(tmp, name, src_dir_fd=dest, dst_dir_fd=dest, follow_symlinks=False)
                return name
            except FileExistsError:
                continue
        raise ValueError('too many versions')
    finally:
        os.unlink(tmp, dir_fd=dest)


def archive(src, folder):
    home = folder.parent.parent
    with directory(home) as base, directory(src.parent.relative_to(home), parent=base) as root:
        if stat.S_ISLNK(os.stat(src.name, dir_fd=root, follow_symlinks=False).st_mode):
            return None
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(src.name, flags, dir_fd=root), 'rb') as source:
            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('not a standalone file')
            with directory(folder.relative_to(home), parent=base, create=True) as dest:
                name = publish(source, src, dest)
                # Do not rewrite the reply to a directory swapped during the copy.
                with directory(folder) as current:
                    if not os.path.sameopenfile(current, dest):
                        raise ValueError('archive directory changed')
                return folder/name


def save(home, sid, text):
    if not valid(sid) or not home.is_absolute():
        return None
    root = stage(home, sid)
    try:
        with directory(root):
            pass
    except (OSError, ValueError):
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
        if p.parent != root or p.name.startswith('.'):
            continue
        try:
            if p not in saved:
                target = archive(p, home/'session-files'/sid)
                if target is None:
                    continue
                saved[p] = target
            lines[i] = line.replace(raw, str(saved[p]), 1)
        except (OSError, ValueError):
            logging.getLogger(__name__).warning('session-files: archive failed', exc_info=True)
            errors = True
    if errors:
        lines.append('\n\nSome files could not be saved. Links to those files still point to temporary storage and may stop working.')
    return ''.join(lines) if saved or errors else None


def finish(response_text='', session_id='', **kw):
    return save(Path(get_hermes_home()).absolute(), session_id, response_text)


def register(ctx):
    ctx.register_hook('pre_llm_call', prepare)
    ctx.register_hook('transform_llm_output', finish)
