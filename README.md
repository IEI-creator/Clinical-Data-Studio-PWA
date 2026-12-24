# Clinical Data Studio — PWA 0.2

Prototipo di ricerca non validato. Usare soltanto dati fittizi fino alla validazione istituzionale. Non caricare mai dati clinici su GitHub.

## Aggiornamento del repository già funzionante

1. Estrarre lo ZIP aggiornamento 0.2.
2. Nel repository esistente `IEI-creator/Clinical-Data-Studio-PWA`, scheda **Code**, selezionare **Add file > Upload files**. Trascinare i file e la cartella `site` contenuti nello ZIP, conservando i percorsi. NON trascinare la cartella esterna che contiene l'aggiornamento.
3. Verificare che `build.mjs`, `ontology_build.py`, `README.md` siano nella root e `index.html`, `timeline.html`, `ontology-data.js` siano dentro `site/`. Lasciare intatti gli altri file di `site` (`anonymizer.html`, icone e manifest), `package.json` e `.github/workflows/pages.yml`.
4. Commit changes direttamente in `main`. Il workflow già presente viene avviato automaticamente. Se necessario: Actions > Publish Clinical Data Studio PWA > Run workflow.
5. Dopo build e deploy verdi, aprire la stessa URL di prima. Ricaricare dopo l'aggiornamento della cache. Controllare che nell'intestazione compaia v0.2. Nella sezione Ontologie controllare lo stato effettivo dei dataset. La build può riuscire anche se uno o più cataloghi non vengono scaricati: in tal caso appare NON CARICATO e viene usato il subset locale per la risorsa mancante.
6. Verificare con un caso fittizio, poi in modalità aereo. Non occorre Python sul proprio PC: il nuovo script usa Python 3 già disponibile nel runner GitHub Actions.

Per una nuova installazione completa si può usare il pacchetto completo, seguendo la procedura originale: creare il repository, caricare `site/`, `build.mjs`, `ontology_build.py`, `package.json`, `README.md` e creare `.github/workflows/pages.yml` con il contenuto di `WORKFLOW.txt`. Settings > Pages > Source GitHub Actions. L'aggiornamento di un repository esistente NON richiede questo passaggio.

## Uso

Importare PDF testuale, DOCX o TXT nel primo modulo, de-identificare, verificare e confermare la revisione. Premere Invia al classificatore, quindi Estrai eventi. Si apre il Profilo paziente. Gli eventi sono soltanto quelli proposti dal testo o aggiunti manualmente. Rivedere ciascun evento e il relativo contesto, codice, negazione, tempo e valore. La sezione Confronto malattia mostra annotazioni di riferimento per i codici ORPHA estratti, senza modificare i dati clinici. La sezione Ontologie è un catalogo generale, non parte del caso. Le frasi senza corrispondenze sono un controllo parziale della copertura, non una garanzia di estrazione completa.

## Cataloghi

La compilazione scarica risorse pubbliche e prepara un indice locale: HPO OBO (termini attivi, etichette, sinonimi esatti, gerarchia is_a; solo discendenti di Phenotypic abnormality proposti automaticamente); traduzioni italiane HPO Babelon disponibili; Orphadata product1 IT ed EN (nomenclatura); phenotype.hpoa limitato alle righe ORPHA (non OMIM). Le fonti, hash e conteggi sono nel bundle e nel JSON esportato. I cataloghi sono statici e inclusi nella cache offline. Il processo di download delle risorse ufficiali non è stato eseguito in questo ambiente; i parser e l'interfaccia sono stati testati con fixture sintetiche. Il download effettivo va verificato nei log GitHub e nell'app. I file sorgente HPO non vengono modificati: l'app genera un indice derivato per consultazione e ricerca. La versione delle risorse cambia se si ricompila in una data successiva.

LOINC, ATC e HGNC: subset iniziale e importazione di file terminologici locali in memoria, per ricerca/assegnazione manuale. LOINC: file Loinc.csv dall'archivio ufficiale, ATC: CSV/TSV con intestazioni code,label, HGNC: TSV hgnc_complete_set.txt. Le risorse integrali non vengono redistribuite in questo ZIP. Rispettare licenze; SNOMED CT e CIPI restano inseribili manualmente. Le voci locali personalizzate sono esportabili in JSON. Non inserire mai dati dei pazienti nei cataloghi.

Fonti: Human Phenotype Ontology Consortium, Köhler et al. Nucleic Acids Res. doi:10.1093/nar/gkt1026, https://hpo.jax.org/; HPO Internationalisation Effort, https://obophenotype.github.io/hpo-translations/; Orphadata Science, https://sciences.orphadata.com/ (CC BY 4.0, indice derivato); LOINC® e RELMA® sono marchi registrati di Regenstrief Institute, Inc., https://loinc.org/license/; WHO ATC/DDD Index https://atcddd.fhi.no/; HGNC https://www.genenames.org/.

## Esportazioni e limiti

CSV e JSON nativo conservano gli eventi confermati e la cronologia. Il Phenopacket v2 è una bozza limitata a fenotipi HPO e diagnosi ORPHA confermati, con stati presenti/assenti non contraddittori; non conserva l'intera storia clinica, non inferisce l'età di esordio, non è validato contro lo schema. Non include misurazioni, genetica, terapie e procedure, che rimangono nel JSON nativo. Il motore è basato su regole lessicali, non un modello semantico; non garantisce anonimizzazione, estrazione completa o codifica corretta. Nessuna inferenza di malattia o di fenotipo tipico. L'app non invia il testo clinico a servizi remoti; browser e sistema possono conservare dati. Il lettore PDF e l'installazione mobile vanno verificati dopo l'aggiornamento. OCR non incluso. Nessun confronto coorti in questa release.
