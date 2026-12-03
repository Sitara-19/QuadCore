# MediScribe AI — Prescription OCR & Drug Normalization

A beginner-friendly FastAPI prototype for the Part 2 hackathon task.

## Important safety note
This is a learning/hackathon prototype, not a medical device. Never use its output to dispense or administer medicine. A licensed healthcare professional must verify every medicine, strength, dose, frequency and duration. Do not upload real patient records unless your team has authorization, consent, and appropriate privacy/security controls.

## 1. Python version
Use **Python 3.12** for this module. If your computer also has Python 3.14, keep it installed; create this project's virtual environment using the Python 3.12 launcher. PaddlePaddle wheels may not be available for the newest Python versions.

Check:
```powershell
py -0p
```

If Python 3.12 is not listed, install Python 3.12 (64-bit) from https://www.python.org/downloads/ and reopen PowerShell.

## 2. Create and activate environment (Windows PowerShell)
Open PowerShell in this folder:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
```
If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Install packages
Install CPU PaddlePaddle first:
```powershell
python -m pip install paddlepaddle==3.2.0 -i https://www.paddlepaddle.org.cn/packages/stable/cpu/
```
Then install the rest:
```powershell
python -m pip install -r requirements.txt
```
The first PaddleOCR run downloads model files and may take time. Internet is needed for the first download.

## 4. Configure Gemini
1. Open https://aistudio.google.com/app/apikey
2. Create an API key for your own project.
3. Copy `.env.example` and rename the copy to `.env`.
4. Put the key after `GEMINI_API_KEY=`. Do not share it or upload `.env` to GitHub.
5. Keep `GEMINI_MODEL=gemini-2.5-flash` unless your Google AI Studio account does not offer that model; then use a currently available vision-capable Gemini model.

## 5. Run the API
From the project root:
```powershell
uvicorn app.main:app --reload
```
Open:
- API home: http://127.0.0.1:8000/
- Interactive API testing: http://127.0.0.1:8000/docs

In Swagger:
1. Expand `POST /prescription/scan`.
2. Click **Try it out**.
3. Choose a JPG/PNG/WEBP prescription sample.
4. Click **Execute**.
5. Inspect the JSON response.

## 6. API response
The response includes:
- `ocr_text`: combined OCR text
- `ocr_segments`: detected text regions with PaddleOCR confidence scores
- `medicines`: extracted and normalized medicine fields
- `rxnorm_code`: RxNorm identifier when a match is found
- `needs_human_review`: always true

PaddleOCR confidence is for a detected text region/line, not a calibrated confidence score for every individual word. Do not describe it as per-word confidence in the demo. Gemini-generated guesses must not be treated as confidence measurements.

## 7. Indian brand-to-generic dataset
Edit `data/indian_brand_generic.csv`. Add only entries checked against reliable product information by your team/pharmacist. Brand formulations can vary by strength and product; a brand-name match alone does not establish the exact ingredient or dose. The two included rows are seed examples, not a complete or clinically validated database.

## 8. Test 15–20 prescriptions
- Use 15–20 permission-cleared, de-identified sample images or synthetic samples.
- For each sample, manually create ground-truth medicine name, strength, frequency and duration.
- Run the image through `/prescription/scan`.
- Fill `tests/evaluation_template.csv`.
- Calculate field accuracy: (number of exact correct fields / number of non-empty ground-truth fields) × 100.
- Report medicine-name accuracy separately from strength, frequency and duration accuracy.
- Do not claim accuracy based on invented results. A sample size of 15–20 is a small prototype evaluation, not clinical validation.

## 9. Troubleshooting
- `py -3.12` not found: install Python 3.12 and reopen PowerShell.
- Paddle model download fails: check internet and retry. The first run needs model downloads.
- `GEMINI_API_KEY is missing`: check `.env` exists in the project root and the variable name is exact.
- Gemini model unavailable: select a vision-capable model currently available in your AI Studio account and update `GEMINI_MODEL`.
- RxNorm returns no code: this can happen for Indian brand names or products not represented in RxNorm. The code looks up the mapped generic name; no match is returned as null rather than inventing a code.

## 10. RxNorm attribution
If you use NLM RxNorm data, include:
"This product uses publicly available data from the U.S. National Library of Medicine (NLM), National Institutes of Health, Department of Health and Human Services; NLM is not responsible for this product and does not endorse or recommend this or any other product."
