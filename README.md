# Agent Interface with Groq API

A smart interface for interacting with Groq API featuring intelligent task management, export capabilities (PDF, Excel, JSON, Text), and natural language task recognition.

## Features

- 💬 **Chat Interface**: Send messages to Agent (Groq API) and get responses
- 🤖 **Smart Task Recognition**: Automatically detects and extracts tasks, schedules, and events from natural language
- 📋 **Task Manager**: Editable table to manage tasks with dates, times, and status
- 📊 **Data Input**: Optionally provide structured data (JSON, CSV) with your prompts
- 📄 **PDF Export**: Export responses as PDF documents
- 📊 **Excel Export**: Export responses as Excel spreadsheets with structured data
- 📋 **JSON Export**: Export responses as JSON files
- 📝 **Text Export**: Export responses as plain text files
- 💭 **Conversation History**: Keep track of your chat history

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your Groq API key:
   - Get your free API key from: https://console.groq.com/keys
   - Create a `.env` file:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL=llama-3.3-70b-versatile
   ```

## Usage

Run the application:
```bash
streamlit run app.py
```

Or use the launcher:
```bash
python -m streamlit run app.py
```

## How It Works

1. Enter your message/prompt in the chat input
2. Optionally provide structured data (JSON, CSV, etc.)
3. Click "Send to Agent" to get AI response
4. View the response in the response area
5. If your prompt contains tasks/schedules, they'll be automatically added to the Task Manager
6. Export the response in your preferred format (PDF, Excel, JSON, or Text)
7. Manage tasks in the Task Manager tab - edit, update status, and view by datetime

### Task Manager

The Task Manager intelligently recognizes tasks and schedules from natural language:
- **Smart Detection**: Uses AI to understand if your prompt contains tasks/schedules
- **Automatic Extraction**: Parses dates, times, and descriptions from your messages
- **Editable Table**: View and edit tasks with datetime ordering
- **Status Tracking**: Mark tasks as pending, in-progress, or completed

Example prompts that trigger task extraction:
- "I will watch the next three matches for Egypt football team"
- "Remind me to study tomorrow at 6pm"
- "I have a meeting next Monday at 2pm"

## Export Formats

### PDF
- Professional document with user input and Groq response
- Includes timestamp and formatting

### Excel
- Structured data extracted from response
- Can include lists, tables, or custom data
- Easy to work with in spreadsheet applications

### JSON
- Complete response with metadata
- Includes timestamps, token usage, and full conversation

### Text
- Plain text format
- Simple and readable

## Available Models

Groq supports various models:
- `llama-3.3-70b-versatile` (default, recommended)
- `llama-3.1-8b-instant` (faster, lighter)
- `llama-3.1-70b-versatile` (deprecated - use llama-3.3-70b-versatile instead)
- `mixtral-8x7b-32768`
- `gemma-7b-it`

Change the model in your `.env` file.

## Project Structure

```
├── app.py              # Main Streamlit application
├── groq_interface.py   # Groq API communication
├── task_manager.py     # Task storage and management
├── task_parser.py      # Natural language task parsing
├── config.py           # Configuration
├── tasks.json          # Task storage (auto-generated)
└── requirements.txt
```

## License

MIT
