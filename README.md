# AI Shopping List Agent

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-000000?style=flat-square&logo=ollama&logoColor=white)](https://ollama.com/)
[![LangChain](https://img.shields.io/badge/LangChain-LLM_Integration-1C3C3C?style=flat-square&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Speech Recognition](https://img.shields.io/badge/Speech-Recognition-4285F4?style=flat-square&logo=google&logoColor=white)](https://pypi.org/project/SpeechRecognition/)
[![OpenPyXL](https://img.shields.io/badge/OpenPyXL-Excel_Automation-217346?style=flat-square&logo=microsoftexcel&logoColor=white)](https://openpyxl.readthedocs.io/)
[![License](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-blue?style=flat-square)](LICENSE.md)

*Voice-controlled shopping list assistant using Python, Ollama, speech recognition, and Excel persistence.*

## Overview

A small academic and personal AI automation project demonstrating local LLM integration, speech recognition, and Excel automation.

The application accepts Portuguese voice commands or text input, uses Ollama to extract product names, and stores the shopping list in an Excel workbook. It can also open a WhatsApp sharing link containing the current list.

## Project context

The project was originally developed as an academic activity and later reorganized as a portfolio project. Its purpose is to provide a compact, practical example of AI-assisted automation with Python.

## Features

- ✅ Voice command recognition in Brazilian Portuguese
- ✅ Text input fallback
- ✅ Local LLM processing with Ollama and LangChain
- ✅ Add, remove, and display shopping-list items
- ✅ Excel workbook persistence
- ✅ WhatsApp sharing link

## How it works

1. Python identifies the requested action using a small keyword list.
2. Add and remove commands are sent to the selected Ollama model to extract the product name.
3. The application updates the local Excel workbook.
4. Listing and WhatsApp sharing do not call the LLM.

## Tech stack

### Programming language

- Python 3.10+

### Artificial intelligence

- Ollama
- LangChain Ollama

### Libraries

- SpeechRecognition
- OpenPyXL
- PyAudio for microphone access

### Storage

- Excel workbook (`.xlsx`)

## Project structure

```text
ai-shopping-list-agent/
├── src/
│   └── main.py
├── examples/
│   └── shopping_list_example.xlsx
├── docs/
│   └── images/
├── .gitignore
├── LICENSE.md
├── README.md
└── requirements.txt
```

## Getting started

### Requirements

- Python 3.10 or newer
- [Ollama](https://ollama.com/) installed and running
- The configured Ollama model—the default is `llama3`
- A microphone and PyAudio when using voice mode
- Internet access for Google's speech recognition service when using voice mode

### Installation

```bash
git clone <your-repository-url>
cd ai-shopping-list-agent
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependencies and download the default model:

```bash
python -m pip install -r requirements.txt
ollama pull llama3
```

> [!NOTE]
> PyAudio installation can require a compatible wheel or additional system audio components on Windows. Text mode does not require microphone access. See the [PyAudio installation notes](https://people.csail.mit.edu/hubert/pyaudio/) if installation fails.

### Configuration

The application supports two optional environment variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_MODEL` | `llama3` | Ollama model used to extract product names |
| `SHOPPING_LIST_FILE` | `shopping_list.xlsx` | Path of the generated Excel workbook |

PowerShell example:

```powershell
$env:OLLAMA_MODEL = "llama3"
$env:SHOPPING_LIST_FILE = "data\my_list.xlsx"
```

## Running locally

Voice mode:

```bash
python src/main.py
```

Text-only mode:

```bash
python src/main.py --text
```

If voice capture fails, the application offers text input for that command.

## Usage examples

The command vocabulary is Portuguese because the original project targets Brazilian Portuguese:

```text
adicionar maçã verde
remover maçã verde
mostrar minha lista
enviar a lista
sair
```

The repository includes `examples/shopping_list_example.xlsx` as a sample workbook. Runtime changes are written to `shopping_list.xlsx` by default and are intentionally ignored by Git.

## Limitations

- Ollama must be installed and running locally.
- The selected Ollama model must already be available.
- Action detection uses a small keyword list, not a general command parser.
- Speech recognition depends on microphone configuration and Google's recognition service.
- PyAudio installation may require additional setup on Windows.
- Excel persistence does not support concurrent writers.
- This is an educational project, not a production-ready assistant.

## Roadmap

- Better command parser
- GUI or web interface
- Improved validation
- Multi-language support
- Better test coverage
- Docker setup
- More robust file storage

## License

This project is source-available under the [PolyForm Noncommercial License 1.0.0](LICENSE.md).

- Academic, educational, and personal study are allowed.
- Commercial use requires prior written authorization from the author.

## Author

Felipe Ribas Boaretto
