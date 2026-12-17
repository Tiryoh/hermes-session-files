import os
from pathlib import Path
import runpy
import stat
from tempfile import TemporaryDirectory
import unittest


plugin = runpy.run_path(str(Path(__file__).with_name('__init__.py')))


class SessionFilesTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.stage = self.home / 'cache/scratch/outgoing-chat1'
        self.stage.mkdir(parents=True)
        self.dest = self.home / 'session-files/chat1'
        self.src = self.stage / 'a.html'
        self.src.write_bytes(b'first')
        self.target = self.dest / self.src.name
        self.media = f'MEDIA:{self.src}'

    def reply(self, text, sid='chat1'):
        return plugin['save'](self.home, sid, text) or text

    def test_preview_and_media_survive_cleanup(self):
        pdf = self.stage / 'b.pdf'
        pdf.write_bytes(b'pdf')
        text = f'::preview{{file="{self.src}"}}\nMEDIA:{pdf}'
        self.assertEqual(self.reply(text), text.replace(str(self.stage), str(self.dest)))
        pdf.unlink()
        self.src.unlink()
        self.assertEqual(self.target.read_bytes(), b'first')
        self.assertEqual((self.dest / pdf.name).read_bytes(), b'pdf')
        self.assertEqual(stat.S_IMODE(self.target.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(self.dest.stat().st_mode), 0o700)

    def test_duplicate_and_revision(self):
        self.assertEqual(self.reply(self.media + '\n' + self.media),
                         f'MEDIA:{self.target}\nMEDIA:{self.target}')
        self.src.write_bytes(b'second')
        self.assertEqual(self.reply(self.media), f'MEDIA:{self.dest}/a-2.html')
        self.assertEqual(self.target.read_bytes(), b'first')
        self.assertEqual((self.dest / 'a-2.html').read_bytes(), b'second')

    def test_partial_failure(self):
        last = self.stage / 'last.txt'
        last.touch()
        bad = self.stage / ('x' * 300)
        text = f'{self.media}\nMEDIA:{bad}\nMEDIA:{last}'
        with self.assertLogs(level='WARNING'):
            out = self.reply(text)
        self.assertIn(f'MEDIA:{self.target}\nMEDIA:{bad}\nMEDIA:{self.dest}/last.txt', out)
        self.assertIn('Some files could not be saved.', out)
        self.assertEqual(sorted(p.name for p in self.dest.iterdir()), ['a.html', 'last.txt'])

    def test_session_boundary(self):
        (self.stage.parent / 'outgoing-chat2').mkdir()
        for sid in ('chat2', '../bad', '', '..'):
            self.assertEqual(self.reply(self.media, sid), self.media)
        self.assertFalse(self.dest.parent.exists())

    def test_exclusions(self):
        incoming = self.home / 'input.txt'
        incoming.write_bytes(b'private')
        link = self.stage / 'link'
        link.symlink_to(incoming)
        hidden = self.stage / '.hidden'
        hidden.touch()
        (self.stage / 'draft').touch()
        text = f'MEDIA:{incoming}\nMEDIA:{link}\nMEDIA:{hidden}\n```\n{self.media}\n```'
        self.assertEqual(self.reply(text), text)
        self.assertFalse(self.dest.exists())

    def test_hard_link(self):
        os.link(self.src, self.home / 'other')
        self.reply(self.media)
        self.assertFalse(self.target.exists())

    def test_destination_symlink(self):
        outside = self.home / 'outside'
        outside.mkdir()
        self.dest.parent.mkdir()
        self.dest.symlink_to(outside, target_is_directory=True)
        self.reply(self.media)
        self.assertEqual(list(outside.iterdir()), [])

    def test_staging_symlink(self):
        other = self.stage.rename(self.home / 'outside')
        self.stage.symlink_to(other, target_is_directory=True)
        self.reply(self.media)
        self.assertFalse(self.target.exists())


if __name__ == '__main__':
    unittest.main()
