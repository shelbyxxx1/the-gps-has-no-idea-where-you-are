import os
from pathlib import Path


JOKE = (
    "Please continue down the footpath; I have checked the gap between the concrete "
    "posts, and your little blue triangle fits comfortably."
)


def main() -> None:
    output_path = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") + "/entry.txt")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(JOKE + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
