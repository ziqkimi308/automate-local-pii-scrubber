# 🛡️ Automated Local PII Scrubber

A zero-leak privacy gatekeeper that masks Personally Identifiable Information (PII) locally before sending text to cloud LLMs, and seamlessly rehydrates the data upon return. 

## 📖 Concept: Mask → Process → Rehydrate
When using cloud frontier models (like Gemini, Claude, or ChatGPT) for large documents, sending raw text risks leaking sensitive data. This project solves that by establishing a strict **trust boundary**:

1. **Mask:** Regex and a local AI model replace sensitive data (names, emails, phones, NRICs) with tokens like `[NAME_1]` or `[EMAIL_1]`.
2. **Process:** The sanitized text is sent to the cloud API. The cloud never sees the real data.
3. **Rehydrate:** The cloud's response is returned locally, and an in-memory dictionary swaps the tokens back to the original text.

## 🔄 The Flow Process

```mermaid
flowchart TD
    subgraph Local ["Local Machine (Secure Trust Boundary)"]
        Raw["Raw Text (Names, Emails, NRICs)"]
        
        subgraph Masking ["Masking Phase"]
            Regex["Tier 1: Regex Masking<br/>(Emails, Phones, NRICs)"]
            LocalLLM["Tier 2: Local LLM (Ollama)<br/>(Names)"]
        end
        
        Sanitized["Sanitized Text<br/>[NAME_1], [EMAIL_1]"]
        Map[("Local Mapping Dictionary<br/>{[NAME_1]: 'Ahmad', ...}")]
        
        subgraph Rehydration ["Rehydration Phase"]
            Swap["Swap Tokens back using Map"]
        end
        
        Final["Final Text (Restored)"]
    end

    subgraph Cloud ["Cloud Environment (Untrusted)"]
        API["Cloud API (e.g., Gemini)"]
        CloudRes["Cloud Response<br/>(Contains Tokens)"]
    end

    Raw --> Regex
    Regex --> LocalLLM
    LocalLLM --> Sanitized
    
    Regex -.->|Record Tokens| Map
    LocalLLM -.->|Record Tokens| Map
    
    Sanitized -->|Send Sanitized Text| API
    API --> CloudRes
    CloudRes -->|Return Response| Swap
    
    Map -.->|Lookup Tokens| Swap
    Swap --> Final
```

## ✨ Features
* **2-Tier Sanitization:** Fast regex for structured data (Email/Phone/NRIC) + local LLM for unstructured data (Names).
* **Zero Cloud Leakage:** Uses `ollama` running on local hardware (e.g., GTX 1660 Ti) as the gatekeeper.
* **Deterministic Tokenization:** Generates unique, incrementing tokens (`[EMAIL_1]`, `[EMAIL_2]`) and reuses them if the same PII appears multiple times.
* **Lossless Rehydration:** Perfectly restores the cloud's summary back to the original context locally.

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Pattern Matching:** `re` (Standard Library)
* **Local AI Engine:** `ollama` (Model: `llama3.2:3b` or `qwen2.5-coder:3b`)

## 🚀 Getting Started

1. **Ensure Ollama is running and the model is pulled:**
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   ```

2. **Set up the environment:**
   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1  # Windows
   pip install ollama
   ```

3. **Run the scrubber:**
   ```bash
   python scrubber.py
   ```

---

## 🧠 Obstacles Conquered & Key Realizations

Building this project was not just about writing code; it was about overcoming implementation flaws and understanding the boundaries of local vs. cloud AI.


### 1. The Invisible Gatekeeper (Privacy Paradox)
*   **The Problem:** Initially, it felt like a contradiction to use an LLM to extract names if the whole point was to avoid exposing data to AI.
*   **The Realization:** The trust boundary is physical, not just digital. `ollama` runs 100% locally on the GPU. It acts as the bouncer standing at the door of the machine. The cloud model *never* sees the raw text, only the local bouncer does.

### 2. Mental Model Shift: `re.sub()` and Lambdas
*   **The Realization:** I initially struggled to understand how `m.group(0)` was being used before the string `s` was even generated. I learned that the `lambda` is a deferred function. It acts as an instruction manual for `re.sub()`. `re.sub()` loops through the string internally, generates a match object `m` for *every* match, passes it to the lambda, and uses the return value as the replacement. 

### 3. Local AI Limitations
*   **The Realization:** Regex is deterministic (it will always find an email). The local LLM is probabilistic. `qwen2.5-coder` is great at code, but terrible at Named Entity Recognition (NER). Switching to `llama3.2:3b` yielded much better name extraction. The `if len(name) > 2 and name in clean:` logic is a crucial safety net for LLM hallucinations.