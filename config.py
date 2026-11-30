import sys # per far terminare prima il programma in caso di errori

# COSTANTI DELL'APPLICAZIONE
MAX_ATTEMPTS = 5
PROVIDERS_NAME = ["Google AI Studio", "OpenRouter","Nvidia NIM", "Cohere", "Locale (Ollama)"]

# Modelli in locale
QWEN_NAME = "qwen2.5-coder:7b"
CODE_LAMA = "codellama:latest"
CODE_GEMMA = "codegemma:latest"
MISTRAL_ORCA = "mistral-openorca:7b"
COGITO = "cogito:8b"
LOCAL_MODELS = [QWEN_NAME, CODE_LAMA, CODE_GEMMA, MISTRAL_ORCA, COGITO]

# Google Ai Studio
GEMINI_3_FLASH  = "gemini-3-flash-preview"
GEMINI_25_LITE  = "gemini-2.5-flash-lite"
GEMINI_31_LITE  = "gemini-3.1-flash-lite"
GEMINI_35_LITE  = "gemini-3.5-flash-lite"
GEMINI_38_FLASH = "gemini-3.8-flash"
GEMINI_MODELS = [GEMINI_3_FLASH, GEMINI_25_LITE, GEMINI_31_LITE, GEMINI_35_LITE, GEMINI_38_FLASH ]

# OpenRouter
NEMOTRON_3_ULTRA      = "nvidia/nemotron-3-ultra-550b-a55b:free"
NEMOTRON_35_LIGHTNING = "nvidia/nemotron-3.5-lightning:free"
NEMOTRON_35_SUPER     = "nvidia/nemotron-3.5-super-vl:free"
OPENROUTER_MODELS     = [NEMOTRON_3_ULTRA,NEMOTRON_35_LIGHTNING, NEMOTRON_35_SUPER]

# Nvidia NIM
MISTRAL_LARGE_4_NVIDIA = "mistralai/mistral-large-4-1t-a52b"
NEMOTRON_ULTRA_NIM="nvidia/nemotron-3-ultra-550b-a55b"
NVIDIA_MODELS = [MISTRAL_LARGE_4_NVIDIA, NEMOTRON_ULTRA_NIM]


# Cohere
COMMAND_A             = "command-a-03-2025"
COMMAND_A_PLUS        = "command-a-plus-05-2026"
COMMAND_A_REASONING   = "command-a-reasoning-08-2025"
COMMAND_R7B           = "command-r7b-12-2024"
COHERE_MODELS         = [COMMAND_A, COMMAND_A_PLUS, COMMAND_A_REASONING, COMMAND_R7B]


def termina_programma(message):
    sys.exit(message)

# provider per gli LLM gestiti tramite UnifiedLLM (senza wrapper dedicati)
UNIFIED_LLM_PROVIDERS = {
    # LOCALE
    QWEN_NAME: "ollama",
    CODE_LAMA: "ollama",
    CODE_GEMMA: "ollama",
    MISTRAL_ORCA: "ollama",
    COGITO: "ollama",
    # GOOGLE AI STUDIO
    GEMINI_3_FLASH: "gemini",
    GEMINI_25_LITE: "gemini",
    GEMINI_31_LITE: "gemini",
    GEMINI_35_LITE: "gemini",
    GEMINI_38_FLASH: "gemini",
}