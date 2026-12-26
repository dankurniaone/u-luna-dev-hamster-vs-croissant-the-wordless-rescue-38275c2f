"""Copy the finished wordless hamster-and-croissant picture to the output."""

import os
import shutil


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as handle:
        header = handle.read(8)
    if header != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if os.path.getsize(source) > 1_048_576:
        raise ValueError("entry.png is over the 1 MiB limit")
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        candidates.append(env_dir)
    candidates.extend(["/output", "output", "."])

    for directory in candidates:
        try:
            os.makedirs(directory, exist_ok=True)
            target = os.path.join(directory, "entry.png")
            if os.path.abspath(target) != os.path.abspath(source):
                shutil.copyfile(source, target)
            return
        except OSError:
            continue
    raise OSError("no writable output directory found")


if __name__ == "__main__":
    main()
