# Neon Vice mod: every story cheat unlocked, using Save Garage's own cheat unlock (challenges.apply_cheats,
# EizoVoid's mapping in cheatdata.py, tested on a PS5 by EizoVoid).
import challenges

ID = 'unlock_all_cheats'
NAME = 'Unlock every story cheat'
DESCRIPTION = 'All 61 story cheats unlocked and usable before the story ends.'
EXPERIMENTAL = False
ORDER = 10


def apply(b, options):
    return challenges.apply_cheats(b, {'cheats': 'all', 'story_flag': True})
