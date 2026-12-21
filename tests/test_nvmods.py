"""Neon Vice custom mods: the registry loads, the catalog lists the example mod, picks are checked, and the example
mod changes a synthetic save the way challenges.apply_cheats does."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import synth  # noqa: F401,E402  (puts engine/ on the path)
import challenges as C  # noqa: E402
import nvmods  # noqa: E402


class NvModsTest(unittest.TestCase):
    def test_catalog(self):
        ids = [r['id'] for r in nvmods.catalog()]
        self.assertIn('unlock_all_cheats', ids)
        self.assertNotIn('my_new_mod', ids)          # the _template is skipped

    def test_check(self):
        self.assertEqual(nvmods.check(['unlock_all_cheats']), [('unlock_all_cheats', {})])
        for bad in (['nope'], ['unlock_all_cheats', 'unlock_all_cheats'], 'unlock_all_cheats', [{'id': 'unlock_all_cheats', 'options': 3}]):
            with self.assertRaises(ValueError):
                nvmods.check(bad)

    def test_apply_goes_through_engine(self):
        seen = []

        def fake(b, choice):
            seen.append(choice)
            return b + b'!', [{'what': 'completion', 'label': 'Cheats', 'from': '0', 'to': '61'}]
        real, C.apply_cheats = C.apply_cheats, fake
        try:
            got, log = nvmods.apply(b'save', [{'id': 'unlock_all_cheats'}])
        finally:
            C.apply_cheats = real
        self.assertEqual(seen, [{'cheats': 'all', 'story_flag': True}])
        self.assertEqual(got, b'save!')
        self.assertEqual(log[0]['label'], 'Neon Vice: Cheats')


if __name__ == '__main__':
    unittest.main()
