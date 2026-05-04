import json
import fitz  # PyMuPDF
from pathlib import Path


def load_json(json_path):
    """
    Loads JSON data.
    Supports either:
    1. A list of objects
    2. A dictionary containing a list under some key
    """
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for value in data.values():
            if isinstance(value, list):
                return value

    raise ValueError("Could not find a list of bbox objects in the JSON file.")


def get_page_number(item):
    """
    Handles possible page number field names.
    Your sample uses: "page number"
    """
    possible_keys = ["page number", "page_number", "page", "pageNumber"]

    for key in possible_keys:
        if key in item:
            return int(item[key])

    raise KeyError(f"No page number found in item: {item}")


def get_bbox(item):
    """
    Handles possible bbox field names.
    Your sample uses: "bounding box"
    """
    possible_keys = ["bounding box", "bbox", "bounding_box", "box"]

    for key in possible_keys:
        if key in item:
            bbox = item[key]
            if len(bbox) != 4:
                raise ValueError(f"Invalid bbox: {bbox}")
            return [float(v) for v in bbox]

    raise KeyError(f"No bounding box found in item: {item}")


def get_color(item):
    """
    Returns rectangle color based on heading level/type.
    PyMuPDF uses RGB values from 0 to 1.
    """
    item_type = str(item.get("type", "")).lower()
    heading_level = item.get("heading level", None)

    if item_type == "heading":
        if heading_level == 1:
            return (1, 0, 0)      
        elif heading_level == 2:
            return (0, 0, 1)     
        elif heading_level == 3:
            return (0, 0.6, 0)    
        else:
            return (1, 0.5, 0)    

    return (0.6, 0, 0.8)          


def overlay_bboxes_on_pdf(pdf_path, json_path, output_path):
    items = load_json(json_path)

    doc = fitz.open(pdf_path)

    for item in items:
        try:
            page_number = get_page_number(item)
            page_index = page_number - 1

            if page_index < 0 or page_index >= len(doc):
                print(f"Skipping invalid page number: {page_number}")
                continue

            page = doc[page_index]

            x0, y0, x1, y1 = get_bbox(item)

            rect = fitz.Rect(x0, y0, x1, y1)

            color = get_color(item)

            page.draw_rect(
                rect,
                color=color,
                width=1.2,
                overlay=True
            )

            # Optional label above bbox
            label = item.get("level") or item.get("type") or ""
            content = item.get("content", "")

            label_text = str(label)

            if content:
                label_text += f": {content[:40]}"

            label_point = fitz.Point(x0, max(y0 - 4, 0))

            page.insert_text(
                label_point,
                label_text,
                fontsize=6,
                color=color,
                overlay=True
            )

        except Exception as e:
            print(f"Skipping item due to error: {e}")

    doc.save(output_path)
    doc.close()

    print(f"Saved annotated PDF to: {output_path}")
if __name__ == "__main__":
    pdf_path = "1__Harman.pdf"
    json_path = "output\\1__Harman.json"
    output_path = "output_with_bboxes.pdf"

    overlay_bboxes_on_pdf(pdf_path, json_path, output_path)