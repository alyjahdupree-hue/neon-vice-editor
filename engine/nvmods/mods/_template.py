# Copy this file to a new name without the leading "_" (for example max_hunger.py) to make a new mod.
# Files starting with "_" are skipped, so this template never shows in the app.
import featurelib as fl

ID = 'my_new_mod'
NAME = 'My new mod'
DESCRIPTION = 'What it changes, in one line the customer understands.'
EXPERIMENTAL = True          # keep True until it has loaded fine in game on a real PS5
ORDER = 500


def apply(b, options):
    s = fl.Save(b)           # featurelib reads the save's sections; edit by splicing values (see featurelib.py)
    raise fl.FeatureError('not_built_yet')   # replace with the real change, then: return new_bytes, log_rows
