"""Build only validated sources, then check the rendered site before publishing."""

import re
import subprocess
import sys
from pathlib import Path

from check_site import check_source, read_posts


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    errors = check_source(root)
    if errors:
        raise SystemExit("\n".join(errors))
    subprocess.run(["bundle", "exec", "jekyll", "build"], cwd=root, check=True)
    subprocess.run(
        [sys.executable, "scripts/check_site.py", "_site"], cwd=root, check=True
    )
    for post in read_posts(root).values():
        page = root / "_site" / post["permalink"].lstrip("/")
        output = page.read_text()
        # Kramdown emits backslash delimiters. Single dollars are for currency.
        if re.search(r"\\[([]|\$\$|\$[^\s$][^$<>\n]*?(?<!\s)\$(?![\d$])", output):
            raise SystemExit(
                f"{page.name}: unrendered math. Check delimiters and run "
                "python3 scripts/render_equations.py before building."
            )


if __name__ == "__main__":
    main()
