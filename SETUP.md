# Setup Instructions

## Setting up your Google Gemini API Key

1. Get your API key from: https://makersuite.google.com/app/apikey

2. Create a `.env` file in the project root with:

```
GEMINI_API_KEY=your-actual-api-key-here
GEMINI_MODEL=gemini-pro
```

3. Make sure there are no spaces around the `=` sign

4. Save the file

5. Restart the Streamlit app

## Example .env file:

```
GEMINI_API_KEY=AIzaSyAbc123xyz789...
GEMINI_MODEL=gemini-pro
```

**Important:** 
- Never share your API key or commit it to version control!
- Google Gemini API is free for most use cases
- The API key usually starts with `AIza`

## Switching from OpenAI

If you were using OpenAI before, make sure to:
1. Remove `OPENAI_API_KEY` from .env
2. Add `GEMINI_API_KEY` instead
3. The app will automatically use Gemini
