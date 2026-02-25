import os
import json
from pathlib import Path

try:
    from weasyprint import HTML
    import pypdf
except (ImportError, OSError) as e:
    print(f"Warning: PDF generation dependencies not fully available: {e}")
    # We will handle missing HTML/pypdf when they are actually called


def load_template(filepath: str) -> str:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Template not found: {filepath}")
    return path.read_text(encoding="utf-8")

def format_word_grid(words: list) -> str:
    items = [f'<span class="word-item">{word}</span>' for word in words]
    return "\n".join(items)

def format_practice(items: list) -> str:
    html = []
    for item in items:
        html.append(f"""
        <div class="practice-line">
            <span class="practice-label">{item}</span>
            <span class="practice-dashes"></span>
        </div>
        """)
    return "\n".join(html)

def highlight_focus_sounds(chart_html: str, all_sounds: list, focus_sounds: list) -> str:
    cells = []
    for sound in all_sounds:
        if sound in focus_sounds:
            cells.append(f'<div class="grapheme-cell focus">{sound}</div>')
        else:
            cells.append(f'<div class="grapheme-cell">{sound}</div>')
    
    return chart_html.replace("{{GRAPHEME_CELLS}}", "\n".join(cells))

def impose_booklet(input_pdf_path: str, output_pdf_path: str):
    """
    Rearranges A5 portrait pages into A4 landscape spreads for double-sided saddle-stitch printing.
    Imposition order: 16-1, 2-15, 14-3, 4-13, 12-5, 6-11, 10-7, 8-9.
    """
    reader = pypdf.PdfReader(input_pdf_path)
    writer = pypdf.PdfWriter()
    
    num_pages = len(reader.pages)
    if num_pages != 16:
        raise ValueError(f"Booklet imposition requires exactly 16 pages, got {num_pages}")
        
    spreads = [
        (15, 0), (1, 14),
        (13, 2), (3, 12),
        (11, 4), (5, 10),
        (9, 6), (7, 8)
    ]
    
    for left_idx, right_idx in spreads:
        left_page = reader.pages[left_idx]
        right_page = reader.pages[right_idx]
        
        page_width = left_page.mediabox.width
        page_height = left_page.mediabox.height
        
        # Create a blank A4 landscape page (width = 2 * A5 width)
        new_page = pypdf.PageObject.create_blank_page(width=page_width * 2, height=page_height)
        
        # Merge left page at (0, 0)
        new_page.merge_page(left_page)
        
        # Merge right page translated by page_width
        # using Transformation matrix to translate x
        transform = pypdf.Transformation().translate(tx=float(page_width), ty=0)
        right_page.add_transformation(transform)
        new_page.merge_page(right_page)
        
        writer.add_page(new_page)
        
    with open(output_pdf_path, 'wb') as f:
        writer.write(f)

def assemble_book(content: dict, templates_dir: str, output_path: str, impose: bool = True):
    """
    Takes a dictionary of personalised content and injects it into the HTML templates,
    converting the result to a print-ready PDF via WeasyPrint.
    """
    base_dir = Path(templates_dir)
    
    # 1. Load HTML templates
    cover = load_template(base_dir / "cover.html")
    guide = load_template(base_dir / "guide.html")
    chart = load_template(base_dir / "phonics_chart.html")
    story_page = load_template(base_dir / "story_page.html")
    green_words = load_template(base_dir / "green_words.html")
    red_words = load_template(base_dir / "red_words.html")
    questions = load_template(base_dir / "questions.html")
    writing = load_template(base_dir / "writing_practice.html")
    back = load_template(base_dir / "back_cover.html")
    
    # 2. Inject content into slots
    cover = cover.replace("{{BOOK_TITLE}}", content["title"])
    cover = cover.replace("{{CHILD_NAME}}", content["child_name"])
    cover = cover.replace("{{COVER_IMAGE}}", content["images"]["cover"])
    cover = cover.replace("{{LEVEL_SOUNDS}}", content["level_sounds_str"])
    cover = cover.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    cover = cover.replace("{{LEVEL_NUMBER}}", str(content["level"]))
    
    guide = guide.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    
    chart = chart.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    chart = highlight_focus_sounds(chart, content["all_level_sounds"], content["focus_sounds"])
    
    story_pages = []
    for i in range(8):
        page = story_page.replace("{{PAGE_IMAGE}}", content["images"]["story"][i])
        page = page.replace("{{PAGE_TEXT}}", content["story_text"][i])
        page = page.replace("{{PAGE_NUMBER}}", str(i + 4))
        story_pages.append(page)
    
    green_words = green_words.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    green_words = green_words.replace("{{GREEN_WORDS_LIST}}", format_word_grid(content["decodable_words"]))
    
    red_words = red_words.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    red_words = red_words.replace("{{RED_WORDS_LIST}}", format_word_grid(content["tricky_words"]))
    
    questions = questions.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    questions = questions.replace("{{QUESTION_RETRIEVAL}}", content["questions"]["retrieval"])
    questions = questions.replace("{{QUESTION_INFERENCE}}", content["questions"]["inference"])
    questions = questions.replace("{{QUESTION_VOCABULARY}}", content["questions"]["vocabulary"])
    questions = questions.replace("{{QUESTION_PREDICTION}}", content["questions"]["prediction"])
    
    writing = writing.replace("{{LEVEL_COLOUR}}", content["level_colour"])
    writing = writing.replace("{{PRACTICE_INSTRUCTION}}", content["writing_worksheet"]["instruction"])
    writing = writing.replace("{{PRACTICE_ITEMS}}", format_practice(content["writing_worksheet"]["items"]))
    
    back = back.replace("{{TRICKY_WORDS_FLAT_LIST}}", " \u00b7 ".join(content["tricky_words"]))
    
    # 3. Assemble full book HTML
    all_pages_html = [cover, guide, chart] + story_pages + [green_words, red_words, questions, writing, back]
    joined_pages = "\n".join(f'<div class="page-break-wrapper">{p}</div>' for p in all_pages_html)
    
    full_html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <link rel="stylesheet" href="styles.css">
        <style>
            @page {{
                size: A5 portrait;
                margin: 0; 
            }}
            body {{ margin: 0; }}
            .page {{
                margin: 0 !important;
                box-shadow: none !important;
                width: 148mm !important;
                height: 210mm !important;
                page-break-after: always;
            }}
        </style>
    </head>
    <body>
        {joined_pages}
    </body>
    </html>
    """
    
    # 4. Convert to PDF
    tmp_linear_pdf = "temp_linear.pdf" if impose else output_path
    
    if "HTML" not in globals():
        print("\n[WARNING] WeasyPrint is not installed or missing GTK3 dependencies on Windows.")
        print("[WARNING] Skipping PDF generation. However, all HTML/Content generation succeeded!")
        return output_path
        
    HTML(string=full_html, base_url=str(base_dir)).write_pdf(tmp_linear_pdf)
    
    # 5. Booklet Imposition
    if impose:
        if "pypdf" not in globals():
            raise RuntimeError("pypdf is not installed. Run: pip install pypdf")
        impose_booklet(tmp_linear_pdf, output_path)
        if os.path.exists(tmp_linear_pdf):
            os.remove(tmp_linear_pdf)
            
    return output_path
