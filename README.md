# 🚀 LLM Agent Chat CLI

## 📌 Overview
This project is a command-line interface (CLI) application that interacts with a local **Ollama** model (e.g., `qwen3:8b`) to provide an AI chat experience. It supports **streaming responses**, **tool execution**, and **conversation history management** via `/save` and `/load` commands. The application is built in Python with a virtual environment, Git integration, and logging for debugging.

## 🧰 Features
- Interactive CLI for natural language conversations
- Model interaction with Ollama (e.g., `qwen3:8b`)
- Tool execution during conversations
- Conversation history management
- Debug mode for verbose logging
- Customizable toolset

## 📦 Requirements
Install dependencies via `pip install -r requirements.txt`:
```bash
pip install -r requirements.txt
```

**Dependencies**:
- `ollama` (for model interaction)
- `click` (CLI parsing)
- `json` (for saving/loading conversations)
- `logging` (debug output)

## 📦 Installation
1. Clone the repository:
   ```bash
git clone <repository-url>
cd <project-folder>
   ```
2. Set up the virtual environment:
   ```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
   ```
3. Install dependencies:
   ```bash
pip install -r requirements.txt
   ```
4. Ensure Ollama is running:
   ```bash
ollama serve
   ```
5. Pull the model (if not already present):
   ```bash
ollama pull qwen3:8b
   ```

## 🚀 Usage
Run the CLI:
```bash
python cli.py
```

### 📝 Available Commands
- `/clear`: Clear conversation history
- `/exit`: Exit the application
- `/help`: Show this help message
- `/save <filename>`: Save the conversation to a file (e.g., `chat.json`)
- `/load <filename>`: Load a saved conversation

### 🔄 Example Interaction
```bash
💬 You: What is the capital of France?
🤖 Agent: Paris!
```

## 🛠️ Customization
### 🔧 Tools
Extend functionality by editing `tools.py`:
- Add new tools (e.g., `search_web`, `calculate`)
- Define `execute_tool()` logic for each function

### 🧪 Debugging
Enable debug mode by setting the `DEBUG` environment variable:
```bash
DEBUG=1 python cli.py
```

## 📜 License
This project is licensed under the [MIT License](LICENSE). See the `LICENSE` file for details.

## 📌 Notes
- The application relies on a **local Ollama server**. Ensure it's running before starting the CLI.
- If the `qwen3:8b` model is unavailable, the app will auto-select a compatible deepseek model.
- Conversation files are saved in JSON format for easy editing.

## 🤝 Contributing
1. Fork the repository
2. Create a feature branch
3. Submit a pull request with clear documentation of your changes

## 📚 Credits
- **Ollama**: [https://ollama.com](https://ollama.com)
- **Python**: [https://python.org](https://python.org)