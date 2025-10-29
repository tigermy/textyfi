Business List Manager - TXT Edition
![Business List Manager Logo](images/logo.png)
Logo rappresentativo dell'applicazione di gestione liste business

![Python](https://img.shields.io/badge/Python-3.6%252B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%2520%257C%2520macOS%2520%257C%2520Linux-lightgrey)
![Formats](https://img.shields.io/badge/Formats-TXT%2520%257C%2520PDF%2520%257C%2520PNG-orange)

?? Panoramica
Un'applicazione desktop completa per la gestione professionale di liste di attività business, con salvataggio nativo in formato TXT ed esportazione avanzata in PDF e PNG. Ideale per project manager, team leader e professionisti che necessitano di organizzare e tracciare le proprie attività.

?? Caratteristiche Principali
?? Gestione Liste
Crea, rinomina ed elimina liste di attività

Salvataggio automatico in file TXT

Interfaccia intuitiva con visualizzazione organizzata

Statistiche dettagliate su completamento attività

?? Gestione Elementi
Aggiunta rapida di elementi singoli

Aggiunta multipla da testo o incollamento da Excel

Modifica e eliminazione elementi

Segnatura completamento con indicatori visivi

Ricerca e organizzazione avanzata

?? Formati Supportati
TXT nativo - Salvataggio principale

PDF - Esportazione per documenti professionali

PNG - Esportazione per immagini e presentazioni

Import/Export - Scambio dati con altri sistemi

?? Installazione
Prerequisiti
Python 3.6 o superiore

Pip (package manager di Python)

Installazione Dipendenze
bash
# Dipendenze base (obbligatorie)
# tkinter è generalmente incluso con Python

# Per esportazione PDF (opzionale)
pip install reportlab

# Per esportazione PNG (opzionale)
pip install Pillow

# Oppure installa tutto insieme:
pip install reportlab Pillow
Esecuzione
bash
python listsoft.py
?? Struttura Dati
Directory di Salvataggio
text
business_lists/
??? Lista_Progetto_A.txt
??? Lista_Progetto_B.txt
??? Meeting_Settimanale.txt
??? ...
Formato File TXT
txt
# Lista: Progetto Alpha
# Creata: 2024-01-15 14:30:25
# Formato: [ ] = da fare, [x] = completato
#==================================================

[ ] Raccogliere requisiti cliente
[x] Creare documentazione tecnica
[ ] Sviluppare modulo principale
[ ] Testare funzionalità
?? Guida all'Uso
Creare una Nuova Lista
Inserisci il nome nel campo "Crea Nuova Lista"

Clicca "? Crea Lista"

La lista viene automaticamente salvata in TXT

Aggiungere Elementi
Singolo elemento: Usa il campo "Aggiunta Rapida" + Invio

Multipli elementi: Clicca "? Aggiungi Multipli" per incollare un elenco

Gestire Elementi Esistenti
?? Modifica: Doppio click o pulsante "Modifica Elemento"

??? Elimina: Seleziona e clicca "Elimina Elemento"

? Completato: Segna elementi come completati/non completati

Esportazione
?? Esporta in PDF
Seleziona una lista

Clicca "?? Esporta PDF"

Scegli destinazione e salva

Il PDF include statistiche e formato professionale

??? Esporta in PNG
Seleziona una lista

Clicca "??? Esporta PNG"

Scegli destinazione e salva

L'immagine include colori e formattazione

?? Esporta in TXT
Seleziona una lista

Clicca "?? Esporta"

Esporta in formato leggibile per altri programmi

Importazione
Clicca "?? Importa" per caricare liste da file TXT esterni

Supporta vari formati: [x], [ ], ?, ?

?? Funzionalità Avanzate
Statistiche Dettagliate
Percentuale completamento per lista

Conteggio elementi totali e completati

Statistiche globali di tutte le liste

Gestione File
Salvataggio automatico dopo ogni modifica

Backup manuale con "?? Salva Tutto"

Creazione documenti TXT vuoti

Personalizzazione
Interfaccia business-oriented

Colori e icone intuitive

Gestione errori robusta

?? Risoluzione Problemi
Librerie Mancanti
bash
# Se manca ReportLab per PDF:
pip install reportlab

# Se manca Pillow per PNG:
pip install Pillow
Problemi di Encoding
Il programma usa UTF-8 per supportare caratteri speciali

Se incontri problemi con caratteri accentati, verifica l'encoding del sistema

File Non Trovati
I file sono salvati nella cartella business_lists nella stessa directory dell'esecutibile

Verifica i permessi di scrittura nella directory

?? Requisiti di Sistema
Sistema Operativo: Windows 7+, macOS 10.12+, Ubuntu 16.04+

Python: Versione 3.6 o superiore

RAM: 512 MB minimo, 1 GB raccomandato

Spazio Disco: 50 MB per il programma e i dati

??? Sviluppo
Struttura del Codice
text
BusinessListManager/
??? __init__() - Inizializzazione applicazione
??? create_widgets() - Creazione interfaccia
??? load_lists() - Caricamento dati
??? save_list_to_txt() - Salvataggio
??? export_to_pdf() - Esportazione PDF
??? export_to_png() - Esportazione PNG
??? [Altri metodi per gestione liste/elementi]
Estendere le Funzionalità
Il programma è modulare e può essere esteso per:

Aggiungere nuovi formati di esportazione

Implementare sincronizzazione cloud

Aggiungere notifiche e promemoria

?? Licenza
Questo progetto è distribuito sotto licenza MIT. Vedere il file LICENSE per maggiori dettagli.

?? Contribuire
Contributi sono benvenuti! Per contribuire:

Fai un fork del progetto

Crea un branch per la tua feature

Commit delle modifiche

Push al branch

Apri una Pull Request

?? Supporto
Per problemi o suggerimenti:

Controlla la sezione "Risoluzione Problemi"

Verifica che tutte le dipendenze siano installate

Controlla i permessi dei file

Apri una issue sul repository del progetto

Business List Manager - TXT Edition © 2024 - Strumento professionale per la gestione delle attività business

