# LLM-Driven PDDL Domain Generator

Questo progetto è una pipeline automatizzata sviluppata con la libreria **`l2p`** per generare file PDDL (a partire da descrizioni in linguaggio naturale) tramite Large Language Models, integrando un robusto ciclo di validazione semantica e self-correction.

Il repository è strutturato come un framework modulare, progettato per gestire descrizioni di domini esterne, personalizzare i prompt e salvare gli output in modo ordinato.

## 🗺️ Roadmap & Architettura Futura

Attualmente il progetto si concentra sulla generazione robusta e validata dei domini (`main.py` funge da base per il primo modulo). L'evoluzione pianificata del framework prevede la trasformazione in una suite completa multi-script, strutturata come segue:

```text
├── main_domain_generator.py           # SCRIPT 1: Genera solo il file domain.pddl (Stato Attuale)
├── main_problem_generator.py          # SCRIPT 2: Genera solo il file problem.pddl (dato un dominio di riferimento)
├── main_text_domain_generator.py      # SCRIPT 3: Genera, partendo da un file domain.pddl un testo scritto il linguaggio naturale che descrive il dominio del problema.
└── main_pipeline_solver.py            # SCRIPT 4: Pipeline completa (Generazione PDDL + Risoluzione)
```

---

## 📂 Struttura del Progetto

Il repository è organizzato nelle seguenti cartelle principali:
* **`custom_template/`**: Conserva i prompt personalizzati e le regole strutturate per guidare l'LLM nella generazione di Tipi, Predicati e Azioni per il domain.pddl e degli objects, stato iniziale e goal per i problem.pddl.
* **`custom_rules/`**: contiene delle regole aggiuntive che vengono applicate nella validaizone dei file PDDL. 
* **`WrapperClass/`**: contiene delle classi necessarie per rendere compatibili certi provider di LLM con l2p


* **`domain_descriptions/`**: Contiene i file di testo (`.txt`) con le descrizioni dei domini in linguaggio naturale.
* **`problem_descriptions/`**: come il precedente, contenente però la descrizione dei problemi.
* **`cluster/`**: contiene i file necessari per generare il domain.pddl del dominio "farm" su un Server/Cluster.

* **`domains/`**: Cartella di output in cui vengono salvati automaticamente i file `domain.pddl` generati e validati.
* **`problems/`**: Come il precedente, ma per i file `problem.pddl`.


* **`main_domain_generator.py`**: Script principale interattivo per la generazione, validazione ed eventuale correzione autonoma del dominio PDDL.
* **`main_problem_generator.py`**: Script principale interattivo per la generazione, validazione ed eventuale correzione autonoma di problem PDDL.
* **`main_pipeline_solver.py`**: Script che combina `main_domain_generator.py` e `main_problem_generator.py` in un'unico script, aggiungendo l'utilizzo del planner Fast Downward per trovare la soluzione al problema. Non genera un nuovo domain.pddl e/o problem.pddl se si sceglie di utilizzare i file del problema generati precedentemente.

---

## 🚀 Modalità di Esecuzione e Modelli LLM

Il progetto offre due script di avvio distinti, pensati per ambienti di esecuzione differenti. L'elenco esatto dei modelli supportati è in continua evoluzione.

### 1. Esecuzione Locale (`main_domain_generator.py`, `main_problem_generator.py`, `main_pipeline_solver.py`)
Script pensati per l'uso da PC tramite menu interattivo nel terminale per la scelta del provider e del modello. I modelli disponibili si dividono in due categorie:

1. **LLM in locale (Ollama):** esecuzione locale tramite wrapper nativo `UnifiedLLM` di `l2p` (es. `qwen2.5-coder:7b`, `codellama:latest`, `codegemma:latest`, `mistral-openorca:7b`, `cogito:8b`).
2. **LLM in cloud:** accesso tramite API key senza gravare sulle risorse del PC. Nota: i piani gratuiti prevedono limiti d'uso (ad esempio tetti giornalieri di richieste o rate limit). Provider attualmente supportati:
   - **Google AI Studio:** modelli nativi Google gestiti tramite `UnifiedLLM` (es. `gemini-3-flash-preview`, `gemini-2.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-3.5-flash-lite`, `gemini-3.8-flash`).
   - **OpenRouter:** aggregatore multi-autore tramite `OpenRouterLLMWrapper`, usato in particolare per modelli free/open come la famiglia Nemotron (`nvidia/nemotron-3-ultra-550b-a55b:free`, `nvidia/nemotron-3.5-lightning:free`, `nvidia/nemotron-3.5-super-vl:free`).
   - **Nvidia NIM:** endpoint ufficiale Nvidia tramite `NvidiaNimLLMWrapper` (es. `mistralai/mistral-large-4-1t-a52b`, `nvidia/nemotron-3-ultra-550b-a55b`; in base ai test effettuati ha mostrato una latenza superiore rispetto a OpenRouter per motivi ancora da approfondire).
   - **Cohere:** modelli della famiglia Command tramite `CohereLLMWrapper` (es. `command-a-03-2025`, `command-a-plus-05-2026`, `command-a-reasoning-08-2025`, `command-r7b-12-2024`).


### 2. Esecuzione Batch per Server/Cluster (`server_domain_generator.py`)
Script pensato originariamente per l'esecuzione batch tramite **Slurm** su cluster HPC con **Ollama** e modelli di grandi dimensioni (da 27B a 70B di parametri, come `qwen3.8:27b`, `qwen3-coder:30b`, `ornith-1.5:35b` e `llama3.3:70b`).

> **Stato di manutenzione:** questa modalità è **rimasta indietro** rispetto alla pipeline locale/cloud (inclusi i più recenti aggiornamenti del dominio `farm_v6`, dei predicati unari e dei flussi di generazione/risoluzione completi) e, allo stato attuale, supporta solo la generazione del `domain.pddl` per una specifica versione del dominio `farm`. L'autore non sa ancora se proseguirà con l'ulteriore sviluppo dell'implementazione su cluster. 


Puoi visualizzare le opzioni disponibili eseguendo:
```bash
python server_domain_generator.py --help
```

## 🛠️ Requisiti e Configurazione

### 1. Prerequisiti
* **Python 3.12+**
* **Ollama** installato e attivo (necessario se desideri usare un LLM in locale)
* **API Key di Google AI Studio** (necessario solo se desideri usare Gemini)
* **Access Token di Hugging Face** (necessario **solo** se usi `server_domain_generator.py` con modelli "gated" come Gemma)

Se intendi usare un LLM tramite Ollama, devi prima scaricare il modello in locale usando:
```bash
ollama run NomeModello
```
Ad esempio:
```bash
ollama run qwen2.5-coder:7b
```

### 2. Installazione delle Dipendenze
Clona la repository e installa i pacchetti necessari tramite il file requirements.txt:
```bash
git clone https://github.com/tuo-utente/robotic-farm-domain-generator.git
cd robotic-farm-domain-generator

# Creazione dell'ambiente virtuale
python3 -m venv .venv

# Attivazione dell'ambiente virtuale
# in Linux
source .venv/bin/activate
# in Windows
.venv\Scripts\activate.bat

# Aggiornamento pip e installazione delle dipendenze
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configurazione del File .env
Copia il file di esempio .env.example per creare il tuo file di configurazione d'ambiente .env:
```bash
cp .env.example .env
```

Apri il file .env e inserisci la tua chiave API se usi Gemini:
```env
LLM_GEMINI_KEY="la_tua_chiave_api_qui"
```

## 💻 Guida all'Uso
Per prima cosa, Assicurati che la descrizione del tuo dominio sia salvata come file .txt all'interno della cartella domain_descriptions/ (e che il nome sia correttamente puntato in main_domain_generator.py)
### Esecuzione Locale
Assicurati che l'ambiente virtuale sia attivo ed esegui:
```bash
python main_domain_generator.py
```

Per l'esecuzione in un cluster i comandi possono cambiare in base alle istruzioni definite dal proprietario del cluster.

