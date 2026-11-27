"""Entry point for ``python -m text_to_ascii_directory``.

Delegates to :func:`text_to_ascii_directory.cli.main` and exits with its
return code.
"""

import sys

from .cli import main

sys.exit(main())
