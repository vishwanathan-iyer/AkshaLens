# Fabric Sample OCR System (Simplified Architecture)

## 1. Overview

This system is designed to extract structured data from fabric label images using a local OCR model and generate a clean Excel dataset. The architecture is intentionally simplified for reliability, maintainability, and offline operation.

### Key Constraints
- Local execution (no cloud dependency)
- No database (file-based storage)
- No barcode generation
- Minimal infrastructure
- Human-in-the-loop validation

---

## 2. System Architecture

### High-Level Pipeline

```
Input Images → OCR Engine → Parsing → Validation → JSON Storage → Review UI → Excel Output
```

### Core Principle

> JSON files act as the single source of truth instead of a database.

---

## 3. Technology Stack

### Core Components

| Layer | Technology |
|------|-----------|
| OCR Engine | Ollama (DeepSeek-OCR) |
| Backend | Python |
| UI | Streamlit |
| File Monitoring | watchdog |
| Excel Generation | openpyxl |
| Storage | Local filesystem (JSON) |

---

## 4. Folder Structure

```
project/
│
├── input_images/          # Raw images from phone
├── processed/
│   ├── json/              # OCR extracted structured data
│   ├── reviewed/          # Approved records
│   ├── error/             # Failed/invalid entries
│
├── output/
│   └── master.xlsx        # Final Excel file
│
├── app/
│   ├── main.py
│   ├── watcher.py
│   ├── ocr.py
│   ├── parser.py
│   ├── validator.py
│   ├── excel.py
│   └── ui.py
│
└── logs/
```

---

## 5. Data Model (JSON Schema)

Each image produces one JSON file.

```json
{
  "image": "IMG_001.jpg",
  "item_no": "CL8215-2#",
  "color": "BLACK",
  "width": "165CM",
  "weight": "12.2OZ",
  "composition_raw": "59%C 39%T 1%V 1%SP",
  "composition": {
    "cotton": 59,
    "polyester": 39,
    "viscose": 1,
    "spandex": 1
  },
  "shrinkage": {
    "warp": 7,
    "weft": 14
  },
  "ocr_raw": "full extracted text",
  "confidence": 0.9,
  "status": "pending"
}
```

---

## 6. OCR Layer

### Engine: Ollama

#### Setup
```
ollama pull deepseek-ocr
```

#### Execution Flow
1. Image path passed to model
2. Prompt instructs structured JSON output
3. Response captured via API

---

### Multilingual Handling (Chinese → English)

Fabric labels may contain **Chinese text**. The OCR layer must handle multilingual input and normalize all outputs to English.

#### Capability

The OCR engine (DeepSeek-OCR via Ollama) is a **multimodal model** capable of:

- Optical character recognition (OCR)
- Language detection (Chinese / English)
- Translation to English
- Structured data extraction

All of the above are performed in a **single inference step**.

---

### Prompt Design (Production Template)

```
Analyze the provided fabric label image.

1. Extract the following fields:
- item_no
- color
- width
- weight
- composition
- shrinkage

2. The label may contain Chinese text. If any text is in Chinese:
- Translate it to English
- Return only English values

3. Normalize units (e.g., CM, OZ, %)

4. Ensure composition percentages are numeric

5. Return STRICT JSON only. No explanations.
```

---

### Python Integration

```python
import requests

def run_ocr(image_path):
    prompt = f"{image_path}
Analyze fabric label and return structured JSON in English."

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "deepseek-ocr",
            "prompt": prompt,
            "stream": False
        }
    )

    return response.json()["response"]
```

---

### Post-Processing & Validation (Required)

Although the model performs OCR + translation, outputs must be validated.

#### Recommended Safeguards

1. **Normalization dictionaries**

```python
COLOR_MAP = {
    "黑色": "BLACK",
    "蓝色": "BLUE"
}
```

2. **Composition validation**

```
sum(percentages) ≈ 100
```

3. **Raw text retention**

Always store original OCR output:

```json
"ocr_raw": "original extracted text"
```

---

## 7. Parsing Layer

### Strategy: Hybrid (Model + Rules)

The OCR output is not trusted directly. It is normalized using regex and rule-based extraction.

### Example Rules

```python
import re

def extract_width(text):
    match = re.search(r"\\d+\\s?CM", text.upper())
    return match.group(0) if match else None


def extract_shrinkage(text):
    warp = re.search(r"warp[: ](\\d+)%", text.lower())
    weft = re.search(r"weft[: ](\\d+)%", text.lower())
    return {
        "warp": int(warp.group(1)) if warp else None,
        "weft": int(weft.group(1)) if weft else None
    }
```

---

## 8. Validation Layer

### Rules

- Composition percentages ≈ 100%
- Width format must match `\d+CM`
- Shrinkage must contain numeric values
- Required fields must not be null

### Outcomes

| Status | Meaning |
|------|--------|
| pending | Needs review |
| reviewed | Approved |
| error | Parsing failed |

---

## 9. File Watcher

### Library: watchdog

### Behavior

- Monitors `input_images/`
- On new file:
  - Run OCR
  - Parse data
  - Save JSON

---

## 10. Review UI

### Framework: Streamlit

### Features

#### 1. Pending Queue
- List of unreviewed samples

#### 2. Review Panel
- Image preview
- Editable fields
- Highlight missing/invalid values

#### 3. Approve Action
- Updates status
- Moves JSON to `reviewed/`
- Triggers Excel update

---

## 11. Excel Generation

### Library: openpyxl

### Workflow

- Read all reviewed JSON files
- Append/update rows
- Save to `output/master.xlsx`

### Columns

| Column | Source |
|-------|--------|
| Image Name | JSON |
| Item No | JSON |
| Color | JSON |
| Width | JSON |
| Weight | JSON |
| Composition | Derived |
| Shrinkage | Derived |

---

## 12. End-to-End Workflow

### Step 1: Image Capture
User captures images via smartphone and copies to `input_images/`

### Step 2: Auto Processing
System detects new images and runs OCR

### Step 3: JSON Creation
Structured data stored in `processed/json/`

### Step 4: Review
User opens Streamlit UI and validates entries

### Step 5: Approval
Approved entries moved to `reviewed/`

### Step 6: Excel Update
Master Excel file updated automatically

---

## 13. Performance Considerations

- Expected latency: ~1–3 seconds per image
- Batch processing supported via folder drop
- CPU + small GPU sufficient

---

## 14. Advantages

- Extremely simple deployment
- Fully offline
- No database maintenance
- Transparent data (JSON files)
- Easy debugging

---

## 15. Limitations

- No multi-user support
- Limited scalability
- Manual review required
- Search limited to file-based logic

---

## 16. Future Extensions (Optional)

- Add database (PostgreSQL)
- Add barcode generation
- Improve parsing with ML
- Add analytics dashboard
- Multi-user workflow

---

## 17. Summary

This architecture prioritizes simplicity and reliability by:

- Using Ollama for OCR abstraction
- Eliminating database complexity
- Using JSON as a data store
- Introducing a human validation loop

The result is a lightweight, maintainable, and production-usable system for fabric sample digitization.

---

## 18. Non-Technical User Deployment & UX Design

### Objective

Enable a **non-technical user** to run the system with:

- No command-line usage
- No environment setup
- Minimal training

Target experience:

> Double-click → App opens → Upload images → Get Excel

---

## 19. Application Packaging Strategy

### Recommended Approach: PyInstaller (Desktop Executable)

The application should be packaged into a single executable file.

#### User Interaction

```
FabricScanner.exe → Double Click → Application Launches
```

#### Internal Behavior

- Starts backend services
- Connects to Ollama OCR engine
- Launches Streamlit UI
- Opens browser automatically

---

## 20. Application Launcher Design

### Launcher Script (`run_app.py`)

```python
import subprocess
import webbrowser
import time

# Start Streamlit UI
process = subprocess.Popen([
    "streamlit", "run", "app/ui.py"
])

# Wait for server startup
time.sleep(3)

# Open UI in browser
webbrowser.open("http://localhost:8501")
```

---

## 21. Executable Build Process

```bash
pyinstaller --onefile run_app.py
```

### Output

```
FabricScanner.exe
```

---

## 22. End-User Folder Layout

```
FabricScanner/
│
├── FabricScanner.exe
├── input_images/
├── output/
└── README.txt
```

---

## 23. User Interface Design (Streamlit)

### Design Principles

- No technical terminology (avoid "OCR", "JSON")
- Use action-based labels
- Keep UI minimal and guided

---

### Screen 1: Home

- Button: "Open Input Folder"
- Button: "Process Images"
- Status indicator

---

### Screen 2: Review

### Layout Requirement (Structured Like Original Label)

The review screen must visually replicate the **original label structure** to improve usability and reduce cognitive load.

#### UI Layout (Form Grid)

| FIELD | VALUE (Editable) |
|------|------------------|
| ITEM NO. | [ Editable Text ] |
| COLOR | [ Editable Text / Dropdown ] |
| WIDTH | [ Editable Text ] |
| WEIGHT | [ Editable Text ] |
| COMPOSITION | See Subfields Below |
| SHRINKAGE | See Subfields Below |

---

### Composition (Subfields)

Instead of a single string, break into structured inputs:

| Material | % |
|---------|---|
| Cotton | [ ] |
| Polyester | [ ] |
| Viscose | [ ] |
| Spandex | [ ] |
| Other | [ ] |

Rules:
- Total should ≈ 100%
- Allow dynamic addition of materials

---

### Shrinkage (Subfields)

| Direction | Value |
|----------|-------|
| Weft | [ % ] |
| Warp | [ % ] |

---

### Additional Fields (Below Main Label)

These are not part of original label but added for internal standardization:

- **Fabric Type (Dropdown)**
  - Knit, Woven, Denim, Jersey, Rib, Interlock, etc.

---

### Color Field Behavior (Updated)

The **COLOR** field (within main label section) should support:

- Pre-filled OCR value
- Editable text input
- Dropdown suggestions for correction (if empty or incorrect)

#### Dropdown Options (Standardized Values)

- Black, Blue, Grey, White, Red, Green, Navy, Beige, etc.

#### Behavior

- If OCR value exists → show as editable text
- If OCR value is missing/low confidence → prompt user to select from dropdown
- If user selects dropdown → override OCR value

---

### Behavior

- Fields are pre-filled from OCR
- Each field includes a **confidence score** from the OCR model
- User can:
  - Edit incorrect values
  - Add missing values
  - Override OCR outputs

---

### Confidence Visualization (Critical UX Feature)

Each field must be visually annotated with confidence using color coding to guide user attention.

#### Color Coding Scheme

| Confidence Range | UI Color | Meaning |
|------------------|---------|--------|
| High (>90%) | 🟢 Green | Likely correct, minimal review needed |
| Medium (70–90%) | 🟡 Yellow | Review recommended |
| Low (<70%) | 🔴 Red | Requires user correction |

---

### UI Implementation

- Field border color reflects confidence level
- Optional confidence percentage displayed next to field

Example:

```
ITEM NO: [ CL8215-2# ]  (92%)  → Green border
WIDTH:   [ 165CM ]      (75%)  → Yellow border
WEIGHT:  [ 12.2OZ ]     (60%)  → Red border
```

---

### Smart Review Behavior

- Automatically highlight low-confidence fields first
- Option to filter/show only low-confidence entries
- "Approve" button can warn if low-confidence fields are unedited

---

### Data Storage Update

Each field should optionally store confidence:

```json
{
  "item_no": { "value": "CL8215-2#", "confidence": 0.92 },
  "width": { "value": "165CM", "confidence": 0.75 }
}
```

---

---

### Actions

- Approve (saves and moves to reviewed)
- Skip (keep pending)
- Mark Error (moves to error folder)

---

### Data Output Example

```json
{
  "item_no": "CL8215-2#",
  "color": "BLACK",
  "width": "165CM",
  "weight": "12.2OZ",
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
  "status": "reviewed"
}
```

---

Actions:

- Approve
- Skip
- Mark Error

---

### Screen 3: Export

- Button: "Generate Excel"
- Button: "Open Excel File"

---

### Screen 1: Home

- Button: "Open Input Folder"
- Button: "Process Images"
- Status indicator

---

### Screen 2: Review

Layout:

- Left: Image preview
- Right: Editable fields
  - Item No
  - Color
  - Width
  - Composition
  - Shrinkage

Actions:

- Approve
- Skip
- Mark Error

---

### Screen 3: Export

- Button: "Generate Excel"
- Button: "Open Excel File"

---

## 24. User Workflow (Non-Technical)

### Step 1
Double-click:

```
FabricScanner.exe
```

### Step 2
Application opens automatically in browser

### Step 3
Click:

```
Open Input Folder
```

### Step 4
Paste images into folder

### Step 5
Click:

```
Process Images
```

### Step 6
Review extracted data

### Step 7
Click:

```
Generate Excel
```

### Step 8
Excel file opens automatically

---

## 25. Folder Automation

On first run, the system should auto-create required directories:

```python
folders = [
    "input_images",
    "processed/json",
    "processed/reviewed",
    "processed/error",
    "output"
]
```

---

## 26. Ollama Dependency Handling

### Runtime Check

```python
import requests

def check_ollama():
    try:
        requests.get("http://localhost:11434")
        return True
    except:
        return False
```

### UX Behavior

If not running:

- Show message: "OCR Engine not running"
- Provide button: "Start OCR Engine"

---

## 27. Error Handling Strategy

Replace technical errors with user-friendly messages:

| Scenario | Message |
|--------|--------|
| OCR failed | "Image not clear" |
| Missing field | "Some details are missing" |
| Success | "Processed successfully" |

---

## 28. UX Enhancements

Recommended additions:

- Progress bar ("Processing 3 of 20 images")
- Automatic processing on file drop
- Highlight missing/invalid fields
- Bulk approve option

---

## 29. Deployment Considerations

### Advantages

- No installation complexity for users
- Fully offline system
- Single executable distribution

### Risks

- Ollama must be installed beforehand
- Large executable size

---

## 30. Final Outcome

The system becomes:

- A **single-click desktop application**
- Fully local and offline
- Usable by non-technical operators
- Minimal training required

This ensures operational adoption in real-world environments.

---

## 31. Advanced Feature: Hideable Prompt & Template Side Panel

### Objective

Provide a **collapsible side panel** in the UI to allow controlled prompt tuning and supplier-specific handling without modifying code.

---

### UI Design

- Toggle button: "⚙️ Advanced Settings"
- Panel is **collapsed by default** (hidden for non-technical users)
- Expands into a right-side drawer

---

### Panel Sections

#### 1. Prompt Editor (Safe Mode)

Editable text area containing the OCR prompt template.

Features:
- Preloaded with default production prompt
- Editable with guardrails
- Reset to default button

Example:

```
Analyze the fabric label image.
Extract fields and return strict JSON in English.
Handle Chinese text by translating to English.
```

---

#### 2. Supplier Template Selector

Dropdown to switch parsing behavior for different label formats.

Example:

- Supplier A (Standard Grid Label)
- Supplier B (Free Text Label)
- Supplier C (Chinese Dense Label)

---

#### 3. Template-Specific Instructions

Each supplier template can include:

- Field aliases (e.g., "ITEM" vs "ITEM NO")
- Expected layout hints
- Language hints

Example config:

```json
{
  "supplier": "Supplier B",
  "aliases": {
    "item_no": ["ITEM", "STYLE NO"],
    "color": ["COL", "SHADE"]
  }
}
```

---

### Behavior

- Selected template modifies prompt dynamically
- Prompt = Base Prompt + Template Instructions
- Changes apply to subsequent OCR runs only

---

### Safety Controls

To prevent misuse:

- Limit editable region (do not allow JSON schema changes)
- Validate prompt before applying
- Provide "Reset to Default"

---

### Use Cases

#### 1. Quick Prompt Tweaks

- Improve extraction accuracy
- Handle new formatting quirks

#### 2. Multi-Supplier Support

- Different label layouts
- Different languages
- Different field naming conventions

---

### Recommendation

- Store templates in a local config file (`templates.json`)
- Allow UI-based switching
- Avoid exposing this panel to basic users unless needed

---

### Benefit

- Eliminates need for code changes
- Enables rapid adaptation to new suppliers
- Keeps core system stable while allowing flexibility

---

## 32. Branding: Logo & Icon (SVG)

### Primary Logo (SVG)

```xml
<svg width="220" height="120" viewBox="0 0 220 120" xmlns="http://www.w3.org/2000/svg">
  <ellipse cx="110" cy="60" rx="90" ry="40" fill="none" stroke="#1E3A8A" stroke-width="3"/>
  <circle cx="110" cy="60" r="18" fill="#F59E0B"/>
  <circle cx="110" cy="60" r="8" fill="#111827"/>
  <g stroke="#9CA3AF" stroke-width="0.5">
    <line x1="90" y1="60" x2="130" y2="60"/>
    <line x1="110" y1="40" x2="110" y2="80"/>
  </g>
  <text x="110" y="105" font-size="18" text-anchor="middle" fill="#111827" font-family="Arial, sans-serif">
    AkshaLens
  </text>
</svg>
```

---

### App Icon (SVG)

```xml
<svg width="64" height="64" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
  <circle cx="32" cy="32" r="26" fill="#1E3A8A"/>
  <circle cx="32" cy="32" r="12" fill="#F59E0B"/>
  <circle cx="32" cy="32" r="5" fill="#111827"/>
</svg>
```

---

## 33. Streamlit UI Theme

### Theme Configuration

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#F59E0B"
backgroundColor = "#F9FAFB"
secondaryBackgroundColor = "#E5E7EB"
textColor = "#111827"
font = "sans serif"
```

---

### Custom Styling (CSS)

```python
st.markdown("""
<style>
.high-confidence {
    border: 2px solid #10B981;
    border-radius: 6px;
    padding: 4px;
}
.medium-confidence {
    border: 2px solid #F59E0B;
    border-radius: 6px;
    padding: 4px;
}
.low-confidence {
    border: 2px solid #EF4444;
    border-radius: 6px;
    padding: 4px;
}
.section-title {
    font-weight: 600;
    font-size: 18px;
    color: #1E3A8A;
}
</style>
""", unsafe_allow_html=True)
```

---

### Header Layout

```python
st.title("👁️ AkshaLens")
st.caption("Focus. Extract. Structure.")
```

---

## 34. Module & File Naming Structure

### Project Structure

```
akshalens/
│
├── AkshaLens.exe
├── input_images/
├── output/
│
├── app/
│   ├── main.py
│   ├── lens_runner.py
│   ├── config.py
│
├── core/
│   ├── aksha_engine.py
│   ├── lens_parser.py
│   ├── viveka_validator.py
│
├── ui/
│   ├── review_panel.py
│   ├── components.py
│   ├── theme.py
│
├── services/
│   ├── ollama_client.py
│   ├── file_watcher.py
│
├── models/
├── templates/
└── logs/
```

---

### Naming Philosophy

| Component | Name | Meaning |
|----------|------|--------|
| OCR Engine | aksha_engine | perception |
| Parser | lens_parser | focusing |
| Validation | viveka_validator | discernment |
| UI | review_panel | human correction |
| Pipeline | lens_runner | execution flow |

---

## 35. Executable Naming

```
AkshaLens.exe
```

---

## 36. Versioning Strategy

```
AkshaLens v1.0.0
AkshaLens v1.1.0 (multi-supplier support)
AkshaLens v2.0.0 (auto-template detection)
```

---

## 37. Summary of Additions

These additions provide:

- Visual branding assets (logo + icon)
- Consistent UI theme
- Structured module naming
- Deployment-ready executable naming

This ensures the system is not only functional but also **productized and ready for real-world use**.

