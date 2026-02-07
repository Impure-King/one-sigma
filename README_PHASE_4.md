# One Sigma - Phase 4 (Intelligence & Refinement)

## New Features
- **Gemini API Integration**: The agent now uses Google's Gemini 1.5 Flash model to analyze screenshots and make decisions.
- **Settings Page**: A new page to securely save your Google API Key locally.
- **Persona Refinement**: System prompts have been enhanced to include detailed goals, response formats, and persona-specific behaviors.

## How to Enable Intelligence
1.  Get a Google API Key from [Google AI Studio](https://aistudio.google.com/).
2.  Open the One Sigma app.
3.  Navigate to **Settings** via the sidebar.
4.  Enter your API Key and click **Save**.
5.  Start a new test run!

## Agent Behavior
The agent will now:
1.  Capture the screen.
2.  Send the image and persona context to Gemini.
3.  Receive a structured JSON response with an action (click, type, etc.).
4.  Execute the action (or fallback to mock if the API fails).
