# AI Assistant

A powerful, voice-activated personal assistant for Windows, built with Python. This assistant can answer questions, control your PC, open websites, play music, and much more, all through a simple and intuitive voice interface.

## Features

- **Intelligent Question Answering**: Ask any question, and the assistant will find the best answer for you by first checking Wikipedia and then falling back to a general web search.
- **Web & App Control**: 
    - Open popular websites like YouTube, Google, and Stack Overflow.
    - Launch your default browser by saying "launch chrome" or "open chrome."
    - Perform targeted searches on specific websites (e.g., "search for data structures on geeksforgeeks").
- **Productivity & System Control**:
    - Take voice notes.
    - Lock, shut down, restart, hibernate, or log off your PC.
    - Empty the recycle bin.
- **Information & Entertainment**:
    - Play music from your local library, with the ability to search for specific songs.
    - Get the latest news headlines.
    - Hear the current time.
    - Get a random joke.
    - Solve mathematical calculations.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd ai-assistant
    ```

2.  **Install dependencies**:
    Make sure you have Python 3 installed. Then, run the following command to install all the required packages:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure the Assistant**:
    Open the `config.json` file and fill in the required information:
    - `assistant_name`: A name for your assistant.
    - `user_name`: Your name.
    - `wolframalpha_api_id`: Your API ID from WolframAlpha for calculations.
    - `news_api_key`: Your API key from NewsAPI.org for news headlines.
    - `music_directory`: The full path to your music folder (e.g., `"D:\\My Music"`).

## Usage

To start the assistant, run the following command in your terminal:

```bash
python ai_assistant.py
```

The assistant's graphical user interface will appear. Click the "Listen" button and speak your command. 

### Example Commands

- *"what is photosynthesis?"*
- *"launch chrome"*
- *"play a kannada song"*
- *"what's the time?"*
- *"news"*
- *"calculate 100 divided by 5"*
- *"open youtube"*
- *"note"*
- *"joke"*
- *"shutdown"*
