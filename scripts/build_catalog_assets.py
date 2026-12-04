from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pdfplumber
from PIL import Image
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = Path(
    r"D:\电脑软件\xwechat_files\wxid_4flf6lwgli3u22_b3ef\msg\file\2026-12"
)
ENGLISH_PDF = PDF_DIR / "英语参展图册.pdf"
DOOR_PDF = PDF_DIR / "华发木业2026木门图册1.pdf"
VENEER_PDF = PDF_DIR / "华发木皮图册2026.pdf"

IMAGE_DIR = ROOT / "static" / "images"
DATA_DIR = ROOT / "data"
CATALOG_DIR = ROOT / "static" / "catalogs"


ENGLISH_ASSETS = {
    (1, "Im0"): ("hero-walnut.jpg", 1400),
    (1, "Im1"): ("walnut-lounge.jpg", 1800),
    (2, "Im0"): ("ash-interior.jpg", 1800),
    (2, "Im1"): ("door-detail.jpg", 1400),
    (2, "Im2"): ("board-stack.jpg", 1800),
    (3, "Im0"): ("handle-detail.jpg", 1400),
    (3, "Im10"): ("structural-options.jpg", 1800),
    (4, "Im0"): ("project-door.jpg", 2200),
    (4, "Im3"): ("qr-whatsapp.jpg", 700),
    (4, "Im4"): ("qr-wechat.jpg", 700),
}


CATEGORY_META = {
    "影木系列": ("shadow", "Shadow Wood", "影木 / Shadow Wood"),
    "ALPI系列": ("alpi", "ALPI", "ALPI"),
    "半花白橡系列": ("half-oak", "Half-Crown White Oak", "半花白橡 / Half-Crown Oak"),
    "半花胡桃系列": ("half-walnut", "Half-Crown Walnut", "半花胡桃 / Half-Crown Walnut"),
    "半花灰像系列": ("half-grey", "Half-Crown Grey", "半花灰像 / Half-Crown Grey"),
    "半花秋香系列": ("half-autumn", "Half-Crown Autumn", "半花秋香 / Half-Crown Autumn"),
    "半花烟熏系列": ("half-smoked", "Half-Crown Smoked", "半花烟熏 / Half-Crown Smoked"),
    "半花其他纹理系列": ("half-signature", "Half-Crown Signature", "半花其他 / Half-Crown Signature"),
    "白橡系列": ("white-oak", "White Oak", "白橡 / White Oak"),
    "胡桃系列": ("walnut", "Walnut", "胡桃 / Walnut"),
    "黑橡黑杏系列": ("black", "Black Oak & Apricot", "黑橡黑杏 / Black Oak & Apricot"),
    "秋香系列": ("autumn", "Autumn Wood", "秋香 / Autumn Wood"),
    "箭类系列": ("arrow", "Arrow Grain", "箭类 / Arrow Grain"),
    "鸡翅木系列": ("wenge", "Wenge", "鸡翅木 / Wenge"),
    "猫眼树根系列": ("burl", "Cat's Eye Burl", "猫眼树根 / Burl"),
    "烟熏系列": ("smoked", "Smoked", "烟熏 / Smoked"),
    "水曲柳系列": ("ash", "Ash", "水曲柳 / Ash"),
    "柚木酸枝系列": ("teak", "Teak & Rosewood", "柚木酸枝 / Teak & Rosewood"),
}


ENGLISH_SPECIES = {
    "天然影木": "Natural Shadow Wood",
    "石纹木": "Stone Grain",
    "意大利枫影": "Italian Figured Maple",
    "梵高": "Van Gogh",
    "白橡": "White Oak",
    "胡桃木": "Walnut",
    "胡桃": "Walnut",
    "金玉满堂": "Golden Celebration",
    "水芙蓉": "Water Hibiscus",
    "白丝木": "White Silk Wood",
    "乌金木": "Ebony",
    "洗白橡木": "Washed Oak",
    "灰雨点": "Grey Raindrop",
    "黑雨点": "Black Raindrop",
    "浅胡桃": "Pale Walnut",
    "黑橡": "Black Oak",
    "灰橡": "Grey Oak",
    "榆木树瘤": "Elm Burl",
    "白蜡木": "Ash",
    "浣纱橡木": "Washed Oak",
    "双子木": "Twin Grain",
    "天然橡木": "Natural Oak",
    "天然榆木": "Natural Elm",
    "橡木": "Oak",
    "樱桃": "Cherry",
    "榆木": "Elm",
    "半山橡木": "Mountain Oak",
    "饰纹木": "Figured Wood",
    "黑胡桃": "Black Walnut",
    "秋辰胡桃": "Autumn Walnut",
    "檀香影木": "Sandalwood Shadow",
    "洗白秋香": "Washed Autumn",
    "秋香木": "Autumn Wood",
    "瑞士灰梨": "Swiss Grey Pear",
    "银杏": "Ginkgo",
    "洗白银橡": "Washed Silver Oak",
    "烟熏": "Smoked",
    "欧式胡桃": "European Walnut",
    "金丝柚木": "Golden Teak",
    "水曲柳": "Ash",
    "猫眼": "Cat's Eye",
    "雀眼": "Bird's Eye",
    "白影木": "White Figured Wood",
    "红影木": "Red Figured Wood",
    "柚木": "Teak",
    "酸枝": "Rosewood",
}


def save_rgb(image: Image.Image, target: Path, max_width: int, quality: int = 86) -> None:
    image = image.convert("RGB")
    if image.width > max_width:
        height = round(image.height * max_width / image.width)
        image = image.resize((max_width, height), Image.Resampling.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, "JPEG", quality=quality, optimize=True, progressive=True)


def image_by_stem(page, stem: str):
    for image in page.images:
        if Path(image.name).stem == stem:
            return image
    raise LookupError(f"Image {stem} was not found")


def extract_english_assets() -> None:
    reader = PdfReader(str(ENGLISH_PDF))
    for (page_number, stem), (filename, width) in ENGLISH_ASSETS.items():
        image = image_by_stem(reader.pages[page_number - 1], stem)
        source = image.image
        if not filename.startswith("qr-"):
            # Remove the small generation-credit strip at the bottom edge.
            source = source.crop((0, 0, source.width, round(source.height * 0.92)))
        quality = 78 if filename.startswith("hero-") else 86
        save_rgb(source, IMAGE_DIR / filename, width, quality=quality)


def extract_door_assets() -> None:
    reader = PdfReader(str(DOOR_PDF))
    for page_number in (2, 5, 7, 10, 13, 18):
        page = reader.pages[page_number - 1]
        image = max(page.images, key=lambda item: item.image.width * item.image.height)
        save_rgb(
            image.image,
            IMAGE_DIR / f"door-lookbook-{page_number:02d}.jpg",
            max_width=2200,
            quality=84,
        )


def normalize_product_name(text: str) -> str:
    text = re.sub(r"\s+", "", text)
    text = text.replace("(", "（").replace(")", "）")
    return text


def product_code(name: str) -> str:
    clean_name = name.replace("（半花）", "")
    if "-" not in clean_name:
        return ""
    return clean_name.split("-", 1)[1].strip()


def english_product_name(name: str, code: str) -> str:
    for chinese, english in sorted(
        ENGLISH_SPECIES.items(), key=lambda item: len(item[0]), reverse=True
    ):
        if name.startswith(chinese):
            suffix = f" {code}" if code else ""
            return f"{english}{suffix}"
    return f"Veneer {code}".strip()


def assign_names(page, images: list[dict]) -> list[str]:
    words = [word for word in page.extract_words() if word["top"] > 740]
    if not words:
        return [""] * len(images)
    midpoint = page.width / 2
    left = "".join(word["text"] for word in words if (word["x0"] + word["x1"]) / 2 < midpoint)
    right = "".join(word["text"] for word in words if (word["x0"] + word["x1"]) / 2 >= midpoint)
    if len(images) == 1:
        return [normalize_product_name(left + right)]
    return [normalize_product_name(left), normalize_product_name(right)]


def extract_veneers() -> None:
    pdf = pdfplumber.open(str(VENEER_PDF))
    reader = PdfReader(str(VENEER_PDF))
    current_category = "影木系列"
    items: list[dict] = []

    for page_number, page in enumerate(pdf.pages, start=1):
        text = page.extract_text() or ""
        clean_text = text.strip().replace("…", "")
        if clean_text in CATEGORY_META:
            current_category = clean_text
            continue
        if page_number == 59 and clean_text.startswith("白橡系列"):
            current_category = "白橡系列"
            continue

        candidates = [
            image
            for image in page.images
            if image["height"] > 500 and image["width"] > 150 and image["top"] < 100
        ]
        if not candidates:
            continue
        candidates.sort(key=lambda image: image["x0"])
        candidates = candidates[:2]
        names = assign_names(page, candidates)
        category_id, category_en, category_zh = CATEGORY_META[current_category]

        pypdf_page = reader.pages[page_number - 1]
        pypdf_images = {Path(item.name).stem: item for item in pypdf_page.images}
        for index, (position, name) in enumerate(zip(candidates, names)):
            if not name:
                continue
            stem = position["name"]
            image = pypdf_images.get(stem)
            if image is None:
                continue
            suffix = chr(ord("a") + index)
            filename = f"veneer-{page_number:03d}-{suffix}.jpg"
            save_rgb(
                image.image,
                IMAGE_DIR / filename,
                max_width=560,
                quality=84,
            )
            code = product_code(name)
            items.append(
                {
                    "id": f"v-{page_number:03d}-{suffix}",
                    "page": page_number,
                    "name_zh": name,
                    "name_en": english_product_name(name, code),
                    "code": code,
                    "category": category_id,
                    "category_zh": category_zh,
                    "category_en": category_en,
                    "image": f"images/{filename}",
                }
            )
    pdf.close()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "veneers.json").write_text(
        json.dumps(items, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Extracted {len(items)} veneer finishes")


def copy_catalogues() -> None:
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    copies = {
        ENGLISH_PDF: CATALOG_DIR / "HUAMU-English-Catalogue-2027.pdf",
        DOOR_PDF: CATALOG_DIR / "HUAMU-Door-Catalogue-2026.pdf",
        VENEER_PDF: CATALOG_DIR / "HUAMU-Veneer-Catalogue-2026.pdf",
    }
    for source, target in copies.items():
        if target.exists():
            target.chmod(0o666)
        shutil.copyfile(source, target)


def main() -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    extract_english_assets()
    extract_door_assets()
    extract_veneers()
    copy_catalogues()
    print("All catalogue assets are ready")


if __name__ == "__main__":
    main()
