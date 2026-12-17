from pathlib import Path
from tempfile import TemporaryDirectory
import runpy
with TemporaryDirectory() as tmp:
    home=Path(tmp)
    p=Path(__file__).with_name('__init__.py')
    api=runpy.run_path(str(p)) if p.exists() else {}
    assert 'stage' in api, 'missing session staging'
    d=api['stage'](home,'chat1'); d.mkdir(parents=True,exist_ok=True)
    for n in ['a.html','b.pdf','draft.txt']: (d/n).write_bytes(b'first')
    incoming=home/'input.txt';incoming.write_text('private'); (d/'link').symlink_to(incoming)
    text=f'::preview{{file="{d}/a.html"}}\nMEDIA:{d}/b.pdf\nMEDIA:{incoming}\nMEDIA:{d}/link\n```\nMEDIA:{d}/draft.txt\n```'
    out=api['save'](home,'chat1',text); dst=home/'session-files/chat1'
    assert sorted(x.name for x in dst.iterdir())==['a.html','b.pdf']
    assert f'file="{dst}/a.html"' in out and f'MEDIA:{dst}/b.pdf' in out
    assert not api['save'](home,'chat2',text)
    (d/'b.pdf').write_bytes(b'second');api['save'](home,'chat1',text)
    assert (dst/'b.pdf').read_bytes()==b'first' and len(list(dst.glob('*.pdf')))==2
    assert not api['save'](home,'../bad',text)
    print('PASS')
