# AkshaLens - System Architecture Specification

## 1. Overview
AkshaLens is designed to extract structured data from fabric label images using a local multi-modal OCR model and generate a clean Excel dataset. It is a fully offline, local desktop application with file-based JSON storage acting as the single source of truth. The architecture prioritizes simplicity, offline reliability, and an intuitive human-in-the-loop review process.

### Advantages & Limitations
- **Advantages**: No command-line usage, single-executable packaging, fully offline, no database maintenance.
- **Limitations**: No multi-user support, search limited to file logic.
- **Future Extensions**: PostgreSQL integration, barcode generation, analytics dashboard.

## 2. Branding and Identity
- **Product Name & Executable**: `AkshaLens.exe`
- **Design Philosophy**: No technical terminology in the UI; action-based labels; guided, minimal UI. 

### Streamlit UI Theme (`.streamlit/config.toml`)
- **Primary Color**: `#F59E0B` (Gold)
- **Background Color**: `#F9FAFB` (Light Gray)
- **Secondary Background**: `#E5E7EB`
- **Text Color**: `#111827` (Dark Gray)

### App Icon & Logo (SVG)
The system incorporates an app icon and main logo based on these SVG definitions:
```xml
<!-- Primary Logo -->
<svg width="220" height="120" viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="110" cy="60" rx="90" ry="40" fill="none" stroke="#1E3A8A" stroke-width="3"/>
  <circle cx="110" cy="60" r="18" fill="#F59E0B"/>
  <circle cx="110" cy="60" r="8" fill="#111827"/>
  <g stroke="#9CA3AF" stroke-width="0.5">
    <line x1="90" y1="60" x2="130" y2="60"/>
    <line x1="110" y1="40" x2="110" y2="80"/>
  </g>
  <text x="110" y="105" font-size="18" text-anchor="middle" fill="#111827" font-family="Arial, sans-serif">AkshaLens</text>
</svg>

<!-- App Icon -->
<svg width="64" height="64" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <circle cx="32" cy="32" r="26" fill="#1E3A8A"/>
  <circle cx="32" cy="32" r="12" fill="#F59E0B"/>
  <circle cx="32" cy="32" r="5" fill="#111827"/>
</svg>
```

## 3. Technology Stack
| Layer | Technology | Purpose |
| --- | --- | --- |
| **AI/OCR Engine** | Ollama (`deepseek-ocr`) | Local image text extraction, multilingual detection & translation |
| **Backend/Logic** | Python | Core processing & orchestration |
| **UI Framework** | Streamlit | Rapid, user-friendly desktop UI |
| **File Watcher** | `watchdog` | Automated folder monitoring |
| **File I/O** | `openpyxl` & JSON | Data storage and XLSX generation |
| **Packaging** | PyInstaller | Compiling into a single `.exe` file |

## 4. Folder & Module Structure
The modules are semantically named to reflect their purpose mimicking visual processing (aksha = perception).

```text
AkshaLens/
├── AkshaLens.exe
├── input_images/            # User drops images here
├── processed/
│   ├── json/                # Raw parsed JSON data
│   ├── reviewed/            # Approved JSON files
│   └── error/               # Failed/invalid entries
├── output/
│   └── master.xlsx          # Compiled Excel file
├── templates/               # Supplier-specific config templates
├── logs/
│
├── app/
│   ├── main.py
│   ├── lens_runner.py       # Execution flow controller
│   └── config.py
├── core/
│   ├── aksha_engine.py      # OCR / perception layer
│   ├── lens_parser.py       # Data formatting and focusing
│   └── viveka_validator.py  # Discernment and validation
├── services/
│   ├── ollama_client.py     # HTTP integration with Ollama
│   └── file_watcher.py      # Folder automation
└── ui/
    ├── review_panel.py      # Main user review interface
    ├── components.py        # Reusable UI widgets
    └── theme.py             # CSS rendering and styling
```

## 5. Data Model (JSON Single Source of Truth)
Each processed image maps directly to a JSON file. Includes original OCR text, confidence scores, and standardized outputs.

```json
{
  "image": "IMG_001.jpg",
  "item_no": { "value": "CL8215-2#", "confidence": 0.92 },
  "color": { "value": "BLACK", "confidence": 0.95 },
  "width": { "value": "165CM", "confidence": 0.85 },
  "weight": { "value": "12.2OZ", "confidence": 0.50 },
  "composition": {
    "cotton": 59,
    "polyester": 39,
    "viscose": 1,
    "spandex": 1
  },
  "shrinkage": {
    "weft": 14,
    "warp": 7
  },
  "fabric_type": "Knit",
  "color_standardized": "Black",
  "ocr_raw": "original extracted text",
  "status": "pending" 
}
```

## 6. Execution Pipeline & Workflow
1. **Automation Startup**: The user double-clicks `AkshaLens.exe`. The script connects to Ollama, auto-creates required folders, and opens the UI.
2. **Ingestion**: User captures images and drops them into `input_images/`.
3. **Aksha Engine (OCR)**: `file_watcher` catches the file, executes multimodal local OCR + Language Detection + Translation in a single step via the Prompt Template.
4. **Lens Parser**: Normalizes output (e.g. formatting `\d+CM`, converting shrinkage to nested metrics, applying validation rules).
5. **Review UI**: Pending entries are displayed.
6. **Viveka Validation**: Approved entries update their JSON status to `reviewed` and move logically. Errors go to `error/`.
7. **Export**: Processed results synced to `output/master.xlsx`.

## 7. AI Prompts, Templates, and Safe Validation
### Base Template Instructions
- Extract: item_no, color, width, weight, composition, shrinkage.
- Chinese Text: Translate and return only English values.
- Normalization: Retain unit standardizations (CM, OZ, %), enforce numeric percentages.
- Strict Format: Return ONLY JSON.

### Safe Rules & Validation Layer
- Composition subfields must total ~100%.
- Width must match regex similar to `\d+CM`.
- Shrinkage must contain extractable numeric elements for Weft/Warp.
- The raw OCR output is explicitly retained in `ocr_raw`.

## 8. User Interface Specification (Streamlit)
The application spans across three primary screens representing the end-to-end user workflow:

### Screen 1: Home
- **Features**: Status Indicator (Progress bar: "Processing 3 of 20 images").
- **Buttons**:
  - `Open Input Folder` (system opens `input_images/` in file explorer).
  - `Process Images`.

### Screen 2: Review (Pending Queue)
- **Layout**: Left (Image Preview) | Right (Editable semantic fields mirroring the real label).
- **Core Action Buttons**:
  - `Approve`: Saves edits, moves file to `reviewed/`.
  - `Skip`: Keeps element in the pending queue.
  - `Mark Error`: Moves the file to the `error/` folder for review.
- **Granular Editing Elements**:
  - Composition expands to precise rows (Cotton %, Polyester %, etc.).
  - Shrinkage expands to Weft/Warp fields.
  - Fabric Type dropdown: Knit, Woven, Denim, Jersey, Rib, Interlock, etc.
  - Color handling limits to standardized lists but allows user override.
- **Confidence Visualization (CSS Annotations)**:
  - 🟢 **High (>90%)**: Green border.
  - 🟡 **Medium (70-90%)**: Yellow border.
  - 🔴 **Low (<70%)**: Red border.
- **Smart Review Actions**:
  - Automatically highlights/scrolls to low-confidence fields.
  - Allows filtering the list to *only* show low-confidence entries.
  - Displays a warning on 'Approve' if low-confidence tags were left unedited.
  - Allows Bulk Approval.

### Screen 3: Export
- **Buttons**: 
  - `Generate Excel`: Scrapes `reviewed/` JSON list.
  - `Open Excel File`.
- **Excel Output Columns**: 
  1. Image Name
  2. Item No
  3. Color
  4. Width
  5. Weight
  6. Composition (Derived text or breakdown)
  7. Shrinkage (Derived text or breakdown)

## 9. Advanced Features (Prompt Modularity)
An "Advanced Settings" side-panel (collapsible/hidden by default) allows supplier tweaking:
- Edit the safe prompt without altering raw python rules.
- Save and select `Supplier Templates` (e.g. mapping "COL" or "SHADE" back to the standard "color" field for different label vendors).

## 10. Fail-Safes and Error Handling
- **Ollama Missing Check**: Upon start, if `http://localhost:11434` fails, the app provides a friendly message: "OCR Engine not running" and renders a "Start OCR Engine" button.
- **Humanized Application Errors**: Transforms tracebacks into messages: "Image not clear" or "Some details are missing."
