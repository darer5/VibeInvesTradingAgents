# tradingagents/__init__.py

import collections
import collections.abc

# Monkey patch collections for backward compatibility with Python 3.10+
# to fix obsolete third-party imports like 'from collections import Iterable'
# in libraries such as pyecharts (used by xalpha) or other quantitative toolkits.
for attr in ["Iterable", "Mapping", "Sequence", "MutableMapping", "Callable"]:
    if not hasattr(collections, attr) and hasattr(collections.abc, attr):
        setattr(collections, attr, getattr(collections.abc, attr))
