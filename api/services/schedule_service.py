import io
from img2table.document import Image
from img2table.ocr import RapidOCR
from api.utils.quran_pages import get_surah_ayat_by_page

_ocr_engine: RapidOCR | None = None

SCHEDULE_HEADERS = ["no", "nama", "hal", "no_surah", "surah", "ayat", "ket"]

def get_ocr_engine() -> RapidOCR:
    global _ocr_engine
    if _ocr_engine is None:
        _ocr_engine = RapidOCR()
    return _ocr_engine

class ScheduleImportError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
def _normalize_ayat_range(raw_ayat: str) -> tuple[int, int] | None:
    """Parse '48- 56' or '20 - 40' into (48, 56)."""
    match = re.match(r"^\s*(\d+)\s*-\s*(\d+)\s*$", str(raw_ayat))
    if not match:
        return None
    return int(match.group(1)), int(match.group(2))

def validate_and_enrich_row(row: dict) -> dict:
    """Check OCR row against mushaf_pages.json and normalize formatting."""
    hal_str = str(row.get("hal", "")).strip()
    surah_str = str(row.get("no_surah", "")).strip()
    ayat_pair = _normalize_ayat_range(row.get("ayat", ""))

    if not (hal_str.isdigit() and surah_str.isdigit() and ayat_pair):
        row["is_valid_mushaf"] = False
        return row

    page = int(hal_str)
    no_surah = int(surah_str)
    ayat_start, ayat_end = ayat_pair

    # Normalize spacing in ayat string (e.g., "48- 56" -> "48-56")
    row["ayat"] = f"{ayat_start}-{ayat_end}"

    try:
        expected_entries = get_surah_ayat_by_page(page)
    except ValueError:
        row["is_valid_mushaf"] = False
        return row

    matched = next(
        (
            entry for entry in expected_entries
            if entry["no_surah"] == no_surah
            and entry["ayat_start"] == ayat_start
            and entry["ayat_end"] == ayat_end
        ),
        None,
    )

    if matched:
        row["is_valid_mushaf"] = True
        row["canonical_surah"] = matched["surah"]
    else:
        row["is_valid_mushaf"] = False

    return row

def parse_schedule_image(file_bytes: bytes) -> dict:
    if not file_bytes:
        raise ScheduleImportError("Uploaded image file is empty.", status_code=400)

    doc = Image(src=io.BytesIO(file_bytes))
    tables = doc.extract_tables(ocr=get_ocr_engine(), implicit_rows=False, borderless_tables=False)

    if not tables:
        raise ScheduleImportError("No schedule table detected in the uploaded image.", status_code=422)

    table = tables[0]
    df = table.df

    if df.empty:
        raise ScheduleImportError("Detected table has no data rows.", status_code=422)

    # If the header row was captured inside df, drop it so data starts cleanly at Row 1
    first_row_upper = [str(cell).upper() for cell in df.iloc[0].values]
    if any("NAMA" in cell for cell in first_row_upper) and any("SURAH" in cell for cell in first_row_upper):
        df = df.iloc[1:].reset_index(drop=True)

    # Apply the clean column headers
    headers = SCHEDULE_HEADERS if df.shape[1] == len(SCHEDULE_HEADERS) else [f"col_{i}" for i in range(df.shape[1])]
    df.columns = headers

    # Clean "nan" strings and forward-fill vertically merged participant cells
    df = df.replace({"nan": None, "None": None, "": None})
    merged_cols = [col for col in ["no", "nama", "hal"] if col in df.columns]
    if merged_cols:
        df[merged_cols] = df[merged_cols].ffill()

    title = str(table.title).strip().replace("\n", " ") if getattr(table, "title", None) else ""
    rows = [validate_and_enrich_row(r) for r in df.fillna("").to_dict(orient="records")]


    return {
        "title": title,
        "headers": headers,
        "count": int(len(rows)),
        "rows": rows,
    }
