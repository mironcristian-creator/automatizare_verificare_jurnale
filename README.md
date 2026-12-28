# Verificare jurnale SAGA

Aplicație web statică (`verificare-jurnale.html`) pentru verificarea jurnalelor TVA în format PDF exportate din SAGA. Fișierele sunt citite exclusiv local în browser și nu sunt trimise către niciun server.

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
- Export raport Excel (`.xlsx`) folosind `SheetJS`, cu trei foi: `Rezumat`, `Probleme` și `Toate rândurile`.
- Suport pentru tema luminoasă și cea întunecată.

## Utilizare

1. Deschide `verificare-jurnale.html` într-un browser modern (este necesară conexiune la internet pentru bibliotecile `pdf.js` și `xlsx` încărcate de pe CDN).
2. Trage sau selectează unul sau mai multe PDF-uri din SAGA.
3. Verifică lista de erori și avertismente; apasă pe **`Rând #Y`** pentru a sări la înregistrarea din tabelul complet, sau pe numărul paginii / **`PDF`** / **Vezi PDF** pentru a verifica direct rândul evidențiat în PDF viewer-ul integrat.
4. Opțional, apasă **Exportă raportul în Excel (.xlsx)** pentru a descărca raportul.

## Fișiere în proiect

- `verificare-jurnale.html` — aplicația principală (citire PDF, reguli de verificare, afișare și export Excel).
- `salveaza.ps1` — script PowerShell rapid pentru salvarea și trimiterea modificărilor în Git.
- `.gitignore` — ignoră PDF-urile, rapoartele Excel și fișierele temporare.
- `README.md` — documentația proiectului.

## Salvare rapidă în Git

Scriptul `salveaza.ps1` folosește `git` din `PATH`, afișează `git status -s`, face `git add -A` și `git commit` dacă există modificări, și rulează `git push` dacă există un remote configurat:

```powershell
.\salveaza.ps1
# sau cu mesaj personalizat:
.\salveaza.ps1 -Mesaj "Descrierea modificarii"
```

## Note din istoricul modificărilor

- `c391426` — Commit inițial: verificare jurnale SAGA cu export Excel.
- `4397c6c` — Adăugare `.gitignore` pentru PDF-uri, rapoarte Excel și fișiere temporare.
- `39d9054` — Adăugare linkuri către înregistrarea originală pentru erori și avertismente (în pagină și ca hyperlink intern în Excel). Linkurile directe către fișierul PDF (`blob:` URL cu `#page=X`) au fost eliminate deoarece nu au funcționat la testare.
- Adăugare `salveaza.ps1` și `README.md`.
