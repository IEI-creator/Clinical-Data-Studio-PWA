# Clinical Data Studio — PWA v0.1

Prototipo di ricerca integrato, non validato. Non utilizzare dati sanitari reali prima della validazione istituzionale. Non caricare mai dati clinici su GitHub.

## Pubblicazione
1. Creare un nuovo repository `Clinical-Data-Studio-PWA` (pubblico se si vuole usare GitHub Pages gratuito).
2. Caricare il contenuto di questo ZIP: `site/`, `build.mjs`, `package.json`, `README.md`.
3. Se GitHub rifiuta la cartella nascosta, creare direttamente `.github/workflows/pages.yml` nell'editor online, copiando il file `WORKFLOW.txt` (fornito a parte nel pacchetto).
4. Settings > Pages > Source: GitHub Actions. Actions > Publish Clinical Data Studio PWA > Run workflow.
5. Aprire il sito HTTPS e attendere la cache offline. Verificare in modalita aereo. Su Android: Chrome > Installa app; iOS: Safari > Condividi > Aggiungi alla schermata Home.

## Utilizzo
Importare PDF testuale, DOCX o TXT nel primo modulo, de-identificare, verificare e confermare la revisione. Premere Invia al classificatore, quindi Estrai eventi. Rivedere i codici e le date, usare timeline e grafici, esportare gli eventi confermati in CSV o JSON dopo la revisione privacy. Il giorno indice viene trasmesso come riferimento generico, non come data assoluta. I due moduli condividono il testo solo in memoria; il classificatore mantiene una copia separata, da sostituire se si modifica il testo a monte. Azzera sessione ricarica entrambi i moduli.

Dizionari parziali, OCR non incluso, non ancora Phenopackets o confronto coorti. Il software non invia documenti a servizi remoti; GitHub ospita codice e risorse statiche. I file clinici e le esportazioni restano responsabilita dell'utente; browser e sistema possono conservare dati. Il motore basato su regole non garantisce anonimizzazione, completezza, correttezza dei codici o sicurezza clinica.
