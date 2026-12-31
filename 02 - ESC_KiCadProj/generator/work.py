"""Work folder of the generator: ESC_WORK, default /tmp/escm6 (6-layer board)."""
import os
WORK = os.environ.get('ESC_WORK', '/tmp/escm6'); os.makedirs(WORK, exist_ok=True)
