#!/bin/bash
# Word + PDF
cd "$(dirname "$0")"; O=../Livret_Accueil_EDLC.docx
NODE_PATH=$(npm root -g) node livret.js $O && zip -qd $O '*/' >/dev/null; soffice --headless --convert-to pdf --outdir .. $O >/dev/null 2>&1; pdfinfo ../Livret_Accueil_EDLC.pdf | grep -E 'Pages|Page size'
