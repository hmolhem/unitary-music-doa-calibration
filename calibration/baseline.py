"""Make the bit-exact baseline importable.

The estimator models (doa_golden, chain_bitexact, ...) are not copied here. They come from the
master-project repository pynq-z2-unitary-music-doa, included as a git submodule in
external/ and pinned to tag v1.1-masters-final (the version of the final report and the
conference paper). Every script imports this module first.

    git clone --recurse-submodules https://github.com/hmolhem/unitary-music-doa-calibration
    (or, in an existing clone)  git submodule update --init
"""

import os
import sys

BASELINE_PY = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "external", "pynq-z2-unitary-music-doa", "python"))

if not os.path.isfile(os.path.join(BASELINE_PY, "chain_bitexact.py")):
    raise ImportError("baseline submodule missing: run `git submodule update --init` "
                      "in the repository root")
if BASELINE_PY not in sys.path:
    sys.path.insert(0, BASELINE_PY)
