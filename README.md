# Groq API Interface

A simple interface for interacting with Groq API with export capabilities (PDF, Excel, JSON, Text).

## Features

- 💬 **Chat Interface**: Send messages to Groq API and get responses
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
3. Click "Send to Groq" to get AI response
4. View the response in the response area
5. Export the response in your preferred format (PDF, Excel, JSON, or Text)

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
├── config.py           # Configuration
└── requirements.txt
```

## License

MIT
