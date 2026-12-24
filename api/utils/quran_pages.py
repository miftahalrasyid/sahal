import json
from pathlib import Path

# DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "mushaf_pages.json"
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "mushaf_pages_indonesia.json"

with open(DATA_PATH, encoding="utf-8") as f:
    MUSHAF_PAGES: dict[str, list[dict]] = json.load(f)

def get_surah_ayat_by_page(page: int) -> list[dict]:
    """Return Indonesian Surah & Ayah ranges for a Madani Mushaf page (1-604)."""
    if not (1 <= page <= 604):
        raise ValueError("Mushaf page must be between 1 and 604.")
    return MUSHAF_PAGES.get(str(page), [])

def find_page_by_surah_ayat(no_surah: int, ayat: int) -> int | None:
    """Reverse lookup: (Surah number, Ayah number) -> Madani Mushaf page (1-604)."""
    for page_str, entries in MUSHAF_PAGES.items():
        for entry in entries:
            if entry["no_surah"] == no_surah and entry["ayat_start"] <= ayat <= entry["ayat_end"]:
                return int(page_str)
    return None

def search_surah(query: str) -> list[dict]:
    """Search Surahs by partial name or number and return their page ranges."""
    q = query.strip().lower()
    results: dict[int, dict] = {}

    for page_str, entries in MUSHAF_PAGES.items():
        page = int(page_str)
        for entry in entries:
            s_num = entry["no_surah"]
            if q == str(s_num) or q in entry["surah"].lower():
                if s_num not in results:
                    results[s_num] = {
                        "no_surah": s_num,
                        "surah": entry["surah"],
                        "page_start": page,
                        "page_end": page,
                    }
                else:
                    results[s_num]["page_end"] = max(results[s_num]["page_end"], page)

    return list(results.values())
