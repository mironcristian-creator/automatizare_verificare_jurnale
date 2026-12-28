# Verificare jurnale SAGA

Aplicație web (`verificare-jurnale.html`) pentru verificarea jurnalelor TVA în format PDF exportate din SAGA. PDF-urile sunt citite exclusiv local în browser; singurele cereri externe sunt interogările CUI către API-ul public ANAF, trimise doar la click prin serverul local Django (`server.py`).

## Funcționalități

- Încărcarea unuia sau mai multor PDF-uri (drag & drop sau selector de fișiere).
- Extragerea rândurilor și a totalului tipărit din PDF folosind `pdf.js`.
- Reguli de verificare:
  - **Avertisment**: cod fiscal cu prefix `RO` și valoare TVA egală cu `0`.
  - **Eroare**: valoare TVA diferită de `0` fără cod fiscal cu `RO`.
- Validarea sumei TVA calculate față de totalul tipărit în jurnal (semnalează lipsa totalului sau diferențele).
- **Linkuri către înregistrarea originală** pentru fiecare eroare și avertisment:
  - În pagina HTML, coloana **Original** conține linkul **`Rând #Y`**, care deschide automat secțiunea *„Toate rândurile citite”*, face scroll la rândul corespunzător și îl evidențiază temporar.
  - În exportul Excel (`.xlsx`), foaia `Probleme` include coloana **Original** cu hyperlink intern către rândul corespunzător din foaia `Toate rândurile`.
- **PDF viewer integrat** (redat local cu `pdf.js` pe `<canvas>`, side-by-side pe desktop):
  - Buton **Vezi PDF** pentru fiecare fișier încărcat și selector rapid între PDF-uri când sunt mai multe.
  - Clic pe numărul paginii (coloana **Pag.**), pe linkul **`PDF`** din coloana **Original** sau pe **`Vezi totalul`** deschide direct pagina corespunzătoare, face scroll la linie și o evidențiază vizual pe pagină (culoare distinctă pentru eroare, avertisment, rând normal și total).
  - Navigare între pagini (butoane `‹` / `›`, câmp număr pagină, tastele `←` / `→`), zoom (`−` / `+` / `Potrivește`), redimensionare panou (`Lărgește` / `Restrânge`) și închidere cu `Esc`.
- **Popup cu detalii ANAF** (pentru rândurile cu probleme care au CUI românesc, 2–10 cifre, cu sau fără `RO`):
  - Clic pe codul fiscal sau pe linkul **`ANAF`** din coloana **Original** deschide un popup cu datele de la API-ul public ANAF `PlatitorTvaRest/v9/tva` (date generale, status plătitor TVA + perioade TVA, TVA la încasare, inactivitate, Split TVA, RO e-Factura, sediu social și domiciliu fiscal), plus o comparație rapidă față de rândul din PDF.
  - Implicit interoghează la **data facturii** din PDF, cu comutare rapidă pe **Azi**, selectare manuală de dată, **Reîncarcă** și copiere rapidă pentru comanda `curl` și răspunsul JSON.
  - Necesită pornirea prin proxy-ul local (`porneste.bat` / `python server.py --open`), deoarece ANAF nu trimite antete CORS și respinge cererile preflight `OPTIONS` din browser.
- Export raport Excel (`.xlsx`) folosind `SheetJS`, cu trei foi: `Rezumat`, `Probleme` și `Toate rândurile`.
- Suport pentru tema luminoasă și cea întunecată.

## Utilizare

1. **Recomandat (cu detalii ANAF la un click):** dă dublu click pe `porneste.bat` (sau rulează `python server.py --open`). Se deschide automat `http://127.0.0.1:8765/`.
   *Alternativ*, poți deschide `verificare-jurnale.html` direct în browser pentru verificarea PDF-urilor (fără interogare ANAF directă din browser; popup-ul oferă comanda `curl` de copiat).
2. Trage sau selectează unul sau mai multe PDF-uri din SAGA.
3. Verifică lista de erori și avertismente; apasă pe **`Rând #Y`** pentru a sări la înregistrarea din tabelul complet, pe numărul paginii / **`PDF`** / **Vezi PDF** pentru a verifica direct rândul evidențiat în PDF viewer-ul integrat, sau pe **codul fiscal** / **`ANAF`** pentru a vedea detaliile firmei de la ANAF într-un popup.
4. Opțional, apasă **Exportă raportul în Excel (.xlsx)** pentru a descărca raportul.

## Fișiere în proiect

- `verificare-jurnale.html` — aplicația principală (citire PDF, reguli de verificare, afișare, PDF viewer, popup ANAF și export Excel).
- `server.py` — server Django minimal (un singur fișier) care servește `verificare-jurnale.html` și face proxy `/api/anaf` către `https://webservicesp.anaf.ro/api/PlatitorTvaRest/v9/tva` (cache `LocMemCache` 10 min, validare CUI/dată, restrâns la `127.0.0.1`). Folosește Django deoarece Node.js nu este instalat.
- `requirements.txt` — dependența Python (`Django>=5.0`).
- `porneste.bat` — lansator rapid pentru Windows (folosește `.venv` dacă există, instalează Django la nevoie și pornește `server.py --open`).
- `salveaza.ps1` — script PowerShell rapid pentru salvarea și trimiterea modificărilor în Git.
- `.gitignore` — ignoră PDF-urile, rapoartele Excel, fișierele temporare, `.venv/`, `__pycache__/` și `*.pyc`.
- `AGENTS.md` — instrucțiuni pentru agenți (trimitere către `README.md` și regula de actualizare a documentației).
- `README.md` — documentația proiectului.

## Salvare rapidă în Git

Scriptul `salveaza.ps1` folosește `git` din `PATH`, afișează `git status -s`, face `git add -A` și `git commit` dacă există modificări, și rulează `git push` dacă există un remote configurat:

```powershell
.\salveaza.ps1
# sau cu mesaj personalizat:
.\salveaza.ps1 -Mesaj "Descrierea modificarii"
# dacă rularea scripturilor PowerShell este dezactivată:
powershell -ExecutionPolicy Bypass -File .\salveaza.ps1 -Mesaj "Descrierea modificarii"
```

## Note din istoricul modificărilor

- `c391426` — Commit inițial: verificare jurnale SAGA cu export Excel.
- `4397c6c` — Adăugare `.gitignore` pentru PDF-uri, rapoarte Excel și fișiere temporare.
- `39d9054` — Adăugare linkuri către înregistrarea originală pentru erori și avertismente (în pagină și ca hyperlink intern în Excel). Linkurile directe către fișierul PDF (`blob:` URL cu `#page=X`) au fost eliminate deoarece nu au funcționat la testare.
- `93a146b` — Adăugare `salveaza.ps1` și `README.md`.
- `88fe116` — Adăugare `AGENTS.md` cu redirecționare către `README.md`.
- `25eced6` — Adăugare PDF viewer integrat cu evidențiere rânduri.
- `7c88a06` — Adăugare popup ANAF (`PlatitorTvaRest/v9/tva`) cu server proxy Django local (`server.py`, `requirements.txt`, `porneste.bat`).
