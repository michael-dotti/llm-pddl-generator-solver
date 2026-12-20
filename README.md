# LLM-Driven PDDL Domain Generator

Questo progetto è una pipeline automatizzata sviluppata con la libreria **`l2p`** per generare file PDDL (a partire da descrizioni in linguaggio naturale) tramite Large Language Models, integrando un ciclo di validazione semantica e self-correction.

Il repository è strutturato come un framework modulare, progettato per gestire descrizioni di domini esterne, personalizzare i prompt e salvare gli output in modo ordinato.

## 🗺️ Roadmap & Architettura Futura

Il progetto copre già la generazione di domini, problemi e la risoluzione tramite planner; l'evoluzione pianificata prevede l'aggiunta della generazione inversa del testo a partire dal dominio e ulteriori rifiniture:

```text
├── main_domain_generator.py           # SCRIPT 1: Genera solo il file domain.pddl (Disponibile)
├── main_problem_generator.py          # SCRIPT 2: Genera solo il file problem.pddl dato un dominio (Disponibile)
├── main_pipeline_solver.py            # SCRIPT 3: Pipeline completa generazione PDDL + risoluzione (Disponibile)
└── main_text_domain_generator.py      # SCRIPT 4: Genera, da un file domain.pddl, una descrizione in linguaggio naturale (Pianificato)
```

---

## 📂 Struttura del Progetto

Il repository è organizzato nelle seguenti cartelle principali:
- **`custom_template/`**: conserva i prompt personalizzati e le regole strutturate per guidare l'LLM nella generazione di tipi, predicati e azioni per `domain.pddl` e di oggetti, stato iniziale e goal per `problem.pddl`.
- **`custom_rules/`**: contiene regole aggiuntive applicate durante la validazione dei file PDDL.
- **`wrapperClass/`**: contiene i wrapper necessari per rendere compatibili alcuni provider cloud con `l2p`.
- **`domain_descriptions/`**: contiene i file di testo (`.txt`) con le descrizioni dei domini in linguaggio naturale.
- **`problem_descriptions/`**: contiene i file di testo (`.txt`) con le descrizioni dei problemi.
- **`domains/`**: cartella di output in cui vengono salvati i file `domain.pddl` generati e validati.
- **`problems/`**: cartella di output in cui vengono salvati i file `problem.pddl` generati e validati.
- **`solutions/`**: cartella di output in cui vengono salvati i piani generati da Fast Downward.
- **`cluster/`**: cartella prevista per ospitare i file relativi alla generazione del dominio `farm` su cluster.

Moduli di supporto e configurazione (nella root):
- **`config.py`**, **`my_llm.yaml`**, **`llm_factory.py`**, **`pipeline_executor.py`**, **`prompt_manager.py`**, **`requirements.txt`**.

Entry point principali:
- **`main_domain_generator.py`**: script interattivo per generazione, validazione ed eventuale self-correction del dominio PDDL.
- **`main_problem_generator.py`**: script interattivo per generazione, validazione ed eventuale self-correction del problema PDDL.
- **`main_pipeline_solver.py`**: unisce generazione/selezione di dominio e problema in un unico flusso con risoluzione tramite Fast Downward (senza rigenerare i file se scegli di riusare quelli già presenti).

---

## 🚀 Modalità di Esecuzione e Modelli LLM

Il progetto offre due modalità di esecuzione distinte, pensati per ambienti di esecuzione differenti. L'elenco esatto dei modelli supportati è in continua evoluzione.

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
- **API Key di Google AI Studio** (necessario solo se desideri usare Gemini)
- **API Key dei provider cloud aggiuntivi** (necessarie solo per i rispettivi wrapper: OpenRouter, Nvidia NIM, Cohere)
- **Fast Downward** compilato e disponibile sul sistema (necessario per `main_pipeline_solver.py`): il supporto di riferimento e più affidabile è su **Linux** (su macOS e Windows esistono istruzioni di compilazione nella documentazione ufficiale, ma con supporto meno garantito/testato rispetto a Linux). Se lavori su **Windows** e vuoi usare il solver tramite **WSL e VS Code**, trovi la guida passo-passo nella sezione **Risoluzione rapida / FAQ** in fondo a questo `README.md`.
- **Access Token di Hugging Face** (necessario **solo** se usi `server_domain_generator.py` con modelli "gated" come Gemma)

Se intendi usare un LLM tramite Ollama, devi prima scaricare il modello in locale usando:
```bash
ollama run NomeModello
```
Ad esempio:
```bash
ollama run qwen2.5-coder:7b
```

### 2. Installazione delle Dipendenze
Clona la repository e installa i pacchetti necessari tramite il file `requirements.txt`:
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

### 3. Configurazione del File `.env`
Copia il file di esempio `.env.example` per creare il tuo file di configurazione d'ambiente `.env`:
```bash
cp .env.example .env
```

Apri il file `.env` e configura le chiavi dei provider che intendi usare e il percorso dell'eseguibile di Fast Downward:
```env
# Google AI Studio (Gemini)
LLM_GEMINI_KEY="la_tua_chiave_api_qui"

# Provider cloud aggiuntivi
OPENROUTER_API_KEY="la_tua_chiave_openrouter_qui"
NVIDIA_API_KEY="la_tua_chiave_nvidia_nim_qui"
COHERE_API_KEY="la_tua_chiave_cohere_qui"

# Percorso all'eseguibile di Fast Downward (richiesto da main_pipeline_solver.py)
FAST_DOWNWARD_PATH="/percorso/a/fast-downward/fast-downward.py"
```

## 💻 Guida all'Uso
Per prima cosa, assicurati che le descrizioni del dominio e del problema siano salvate come file `.txt` nelle rispettive cartelle `domain_descriptions/` e `problem_descriptions/` (i menu interattivi rilevano i file disponibili).

### Esecuzione Locale

Assicurati che l'ambiente virtuale sia attivo ed esegui lo script corrispondente all'operazione che ti serve:

```bash
python main_domain_generator.py
# oppure:
python main_problem_generator.py
python main_pipeline_solver.py
```

Per l'esecuzione in un cluster i comandi possono cambiare in base alle istruzioni definite dal proprietario del cluster.


---

## ❓ Risoluzione rapida / FAQ

### Come usare Fast Downward su Windows tramite WSL?

La procedura presuppone che tu utilizzi **Visual Studio Code**.

#### 1. Predisposizione del codice (`l2p` + `FAST_DOWNWARD_PATH`)

Verifica che `main_pipeline_solver.py` legga `FAST_DOWNWARD_PATH` dal file `.env`, controlli che il percorso esista e istanzi `FastDownward(executable_path=fd_executable, cleanup_temp_files=True)`:

```python
import os
from pathlib import Path
from l2p.planner_builder import FastDownward, PlanningResult

fd_executable = os.getenv("FAST_DOWNWARD_PATH")
if not fd_executable or not Path(fd_executable).exists():
    termina_programma("Percorso di Fast Downward non configurato o non valido (controlla FAST_DOWNWARD_PATH).")

planner = FastDownward(executable_path=fd_executable, cleanup_temp_files=True)

try:
    result: PlanningResult = planner.run_planner(
        domain_path=str(domain_path),
        problem_path=str(problem_path),
        timeout=60,
    )
except Exception as e:
    termina_programma(f"Errore durante l'esecuzione di Fast Downward: {e}")
```

#### 2. Installare WSL e una distro Linux (es. Ubuntu)
Installa WSL su Windows e una distribuzione Linux (ad esempio Ubuntu), così da disporre di un ambiente Linux integrato.
Istruzioni ufficiali nella [Documentazione ufficiale WSL](https://learn.microsoft.com/en-us/windows/wsl/install).

#### 3. Installare l'estensione WSL in Visual Studio Code
Installa l'estensione ufficiale WSL in VS Code per aprire e modificare i file direttamente dentro l'ambiente Linux.
Consulta la [Pagina ufficiale dell'estensione WSL per VS Code](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-wsl) oppure il [Repository ufficiale dell'estensione](https://github.com/Microsoft/vscode-remote-release).

#### 4. Creare un Classic Token su GitHub
Genera un Personal Access Token (classic) su GitHub per autenticare `git push` e `git pull` dal terminale WSL.

#### 5. Compilare Fast Downward dentro WSL
Apri il Prompt dei comandi (o il terminale) e avvia WSL:

```bash
wsl
cd ~
sudo apt update
sudo apt install -y cmake g++ git make python3
git clone https://github.com/aibasel/downward.git fast-downward
cd fast-downward
./build.py
./fast-downward.py --help
realpath fast-downward.py
```
Se la compilazione va a buon fine, verrà creata la cartella `builds/` dentro `~/fast-downward`.
Copia l'output di `realpath fast-downward.py`: è il valore da inserire in `FAST_DOWNWARD_PATH`.

#### 6. Clonare il repository e configurare l'ambiente in WSL

```bash
cd ~
mkdir -p progetto
cd progetto
git clone https://github.com/michael-dotti/llm-pddl-generator-solver
cd llm-pddl-generator-solver

mv .env.example .env
vi .env
```
> **Consiglio per incollare il `.env` in vim**: prima di incollare esegui `:set paste`, premi `i` per entrare in modalità inserimento, incolla il contenuto, poi esegui `:set nopaste` e salva con `:wq`.

Crea e configura l'ambiente virtuale Python e le credenziali Git:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

git config --global user.name "Tuo Nome"
git config --global user.email "tua@email.com"
git config --global credential.helper store
git push --dry-run
```
Al primo `git push --dry-run` ti verranno chiesti username GitHub e Classic Token, che resteranno salvati tramite `credential.helper store`.


#### 7. Aprire il progetto in VS Code tramite WSL ed eseguire
Dalla cartella del progetto dentro WSL:
```bash
code .
```
Verifica che in basso a sinistra in VS Code compaia l'indicatore WSL, seleziona l'interprete `.venv` di WSL e avvia `main_pipeline_solver.py` (o gli altri script).