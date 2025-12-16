from __future__ import annotations

from tqdm import tqdm
import argparse
from pathlib import Path
from PIL import Image, ImageSequence


def extract_gif_frames(gif_path: Path, out_root: Path, fmt: str = "png") -> Path:
    """
    Read a GIF and save each frame as an image.
    Output folder is created as: out_root / gif_stem
    """
    gif_path = gif_path.expanduser().resolve()
    if not gif_path.exists():
        raise FileNotFoundError(f"GIF not found: {gif_path}")
    if gif_path.suffix.lower() != ".gif":
        raise ValueError(f"Not a .gif file: {gif_path}")

    out_dir = (out_root.expanduser().resolve() / gif_path.stem)
    out_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(gif_path) as im:
        total = getattr(im, "n_frames", None)

        for i, frame in tqdm(
            enumerate(ImageSequence.Iterator(im)),
            total=total,
            desc=f"Extracting {gif_path.name}",
            unit="frame",
        ):
            fr = frame.copy()

            # Ensure consistent saving (handle palette/transparency cleanly)
            if fmt.lower() == "png":
                fr = fr.convert("RGBA") if fr.mode not in ("RGBA", "RGB") else fr
            else:
                fr = fr.convert("RGB")

            out_path = out_dir / f"frame_{i:06d}.{fmt.lower()}"
            fr.save(out_path)

    return out_dir


def main():
    parser = argparse.ArgumentParser(description="Extract frames from a GIF into images.")
    parser.add_argument("gif", type=str, help="Path to input .gif")
    parser.add_argument("--out_root", type=str, default="./frames", help="Root output directory")
    parser.add_argument("--fmt", type=str, default="png", help="Image format to save (default: png)")
    args = parser.parse_args()

    out_dir = extract_gif_frames(Path(args.gif), Path(args.out_root), fmt=args.fmt)
    print(f"Saved frames to: {out_dir}")


if __name__ == "__main__":
    main()
