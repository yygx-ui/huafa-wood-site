from __future__ import annotations

from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parents[1]
CATALOG_DIR = ROOT / "static" / "catalogs"
SOURCE_DIR = Path(
    r"D:\电脑软件\xwechat_files\wxid_4flf6lwgli3u22_b3ef\msg\file\2026-12"
)

CATALOGUES = [
    (
        SOURCE_DIR / "英语参展图册.pdf",
        CATALOG_DIR / "HUAMU-English-Catalogue-2027.pdf",
        1500,
        76,
    ),
    (
        SOURCE_DIR / "华发木业2026木门图册1.pdf",
        CATALOG_DIR / "HUAMU-Door-Catalogue-2026.pdf",
        2400,
        74,
    ),
    (
        SOURCE_DIR / "华发木皮图册2026.pdf",
        CATALOG_DIR / "HUAMU-Veneer-Catalogue-2026.pdf",
        1050,
        72,
    ),
]


def optimize(source: Path, target: Path, width: int, quality: int) -> None:
    source_doc = fitz.open(source)
    target_doc = fitz.open()
    for source_page in source_doc:
        scale = width / source_page.rect.width
        pixmap = source_page.get_pixmap(
            matrix=fitz.Matrix(scale, scale),
            colorspace=fitz.csRGB,
            alpha=False,
        )
        image = pixmap.tobytes("jpeg", jpg_quality=quality)
        target_page = target_doc.new_page(
            width=source_page.rect.width,
            height=source_page.rect.height,
        )
        target_page.insert_image(target_page.rect, stream=image)
    target_doc.set_metadata(
        {
            "title": target.stem.replace("-", " "),
            "creator": "HUAMU INDUSTRIAL",
            "producer": "HUAMU web catalogue",
        }
    )
    temporary = target.with_suffix(".web.pdf")
    target_doc.save(
        temporary,
        garbage=4,
        deflate=True,
        clean=True,
    )
    source_doc.close()
    target_doc.close()
    temporary.replace(target)
    print(
        f"{target.name}: {source.stat().st_size / 1024 / 1024:.1f} MB -> "
        f"{target.stat().st_size / 1024 / 1024:.1f} MB"
    )


def main() -> None:
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    for source, target, width, quality in CATALOGUES:
        optimize(source, target, width, quality)


if __name__ == "__main__":
    main()
