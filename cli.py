#!/usr/bin/env python3
import json
import logging
import os
import traceback
from typing import Literal, Iterable

import ollama
from ollama import ResponseError, ChatResponse

import tools
import utils.log

MODEL = "qwen3:8b"
HOST = "127.0.0.1:11434"
THINKING = [
    'high',
    'medium',
    'low',
    True,
    False,
]

logging.getLogger("httpcore.http11").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger()
if 'DEBUG' in os.environ.keys() and utils.log.strtobool(os.getenv('DEBUG', '')):
    log_level = 'DEBUG'
else:
    log_level = 'INFO'
utils.log.logger_init(logger, log_level)

import argparse


class LLMChat:
    def __init__(self, model: str, host: str):
        self.model = model
        self.client = ollama.Client(host=host)
        self.conversation_history = []
        self.tools = tools.Tools()
        self.thinking_mode: Literal['high', 'medium', 'low'] | bool | Literal[-1] = -1  # could be adjusted on error
        logger.info(f"Initializing model {self.model} on host {host}")

    def chat(self, message: str | None) -> None:
        """Send a message to the model and stream the response with tool usage"""

        if message:
            self.conversation_history.append({"role": "user", "content": message})

        print("\n🤖 Agent: ", end="", flush=True)

        # Prepare the messages for the model
        messages = self.conversation_history.copy()

        if self.thinking_mode == -1:
            logger.info("Executing first model call. Checking thinking capabilities.")
            for thinking_mode in THINKING:
                logger.info(f"Checking think mode {thinking_mode}")
                try:
                    stream = self.client.chat(
                        model=self.model,
                        messages=messages,
                        tools=self.tools.get_tools(),
                        stream=True,
                        think=thinking_mode,
                    )
                    self.handle_response(stream, thinking_mode)
                except ResponseError as e:
                    if e.status_code == 400 and "think value" in e.error:
                        logger.warning(f"Thinking mode {thinking_mode} failed. Adjusting")
                    elif e.status_code == 400 and "does not support thinking" in e.error:
                        logger.warning(f"Thinking mode not supported for model {self.model}.")
                    else:
                        raise
                else:
                    self.thinking_mode = thinking_mode
                    logger.info(f"Found thinking mode {thinking_mode} to be working.")
                    break
        else:
            stream = self.client.chat(
                model=self.model,
                messages=messages,
                tools=self.tools.get_tools(),
                stream=True,
                think=self.thinking_mode,
            )
            self.handle_response(stream)

    def handle_response(self, stream: Iterable[ChatResponse], thinking_mode=None):
        full_response = ""
        thinking_content = ""
        response_content = ""
        tool_calls = []

        for chunk in stream:
            logger.debug(f"Model response chunk: {chunk}")
            if thinking_mode and self.thinking_mode == -1:
                # Set it early to avoid unnecessary iteration on the first recursive call
                self.thinking_mode = thinking_mode
            if 'message' in chunk:
                message_chunk = chunk['message']

                # Handle thinking content (reasoning)
                if 'thinking' in message_chunk and message_chunk['thinking']:
                    thinking_content += message_chunk['thinking']
                    # Print thinking in a different color/style
                    print(f"\033[90m{message_chunk['thinking']}\033[0m", end="", flush=True)

                # Handle regular content
                if 'content' in message_chunk and message_chunk['content']:
                    response_content += message_chunk['content']
                    print(f"\033[0m{message_chunk['content']}\033[0m", end="", flush=True)
                    full_response += message_chunk['content']

                # Collect tool calls
                if 'tool_calls' in message_chunk and message_chunk['tool_calls']:
                    tool_calls.extend(message_chunk['tool_calls'])

        print()  # New line after response

        # Execute tool calls if any
        if tool_calls:
            print("\n🔧 Executing tools...")
            for tool_call in tool_calls:
                tool_result = self.tools.execute_tool(tool_call)
                print(f"Tool {tool_call['function']['name']} result: {tool_result}")

                # Add tool response to conversation
                self.conversation_history.append({
                    "role": "assistant",
                    "content": full_response,
                    "tool_calls": [tool_call]
                })
                self.conversation_history.append({
                    "role": "tool",
                    "content": tool_result,
                    "name": tool_call['function']['name']
                })
            self.chat(None)  # Let agent deal with tools output in a recursive call.

    def run_cli(self):
        """Run the interactive CLI"""
        print("🚀 LLM Agent Chat CLI")
        print("Available commands:")
        print("  /clear - Clear conversation history")
        print("  /exit  - Exit the application")
        print("  /help  - Show this help message")
        print("  /save  - Save conversation to file")
        print("  /load  - Load conversation from file")
        print("-" * 50)

        while True:
            try:
                user_input = input("\n💬 You: ").strip()

                if not user_input:
                    continue

                if user_input.startswith('/'):
                    if user_input == '/exit':
                        print("Goodbye! 👋")
                        break
                    elif user_input == '/clear':
                        self.conversation_history = []
                        print("Conversation history cleared.")
                    elif user_input == '/help':
                        print("Available commands:")
                        print("  /clear - Clear conversation history")
                        print("  /exit  - Exit the application")
                        print("  /help  - Show this help message")
                        print("  /save  - Save conversation to file")
                        print("  /load  - Load conversation from file")
                    elif user_input == '/save':
                        filename = input("Enter filename to save: ").strip()
                        if filename:
                            self.save_conversation(filename)
                    elif user_input == '/load':
                        filename = input("Enter filename to load: ").strip()
                        if filename:
                            self.load_conversation(filename)
                    else:
                        print("Unknown command. Type /help for available commands.")
                else:
                    self.chat(user_input)

            except KeyboardInterrupt:
                print("\n\nGoodbye! 👋")
                break
            except Exception as e:
                logger.error(f"{e}\n{traceback.format_exc()}")
                print(f"\n❌ Error: {str(e)}")

    def save_conversation(self, filename: str):
        """Save conversation history to a file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.conversation_history, f, indent=2)
            print(f"Conversation saved to {filename}")
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            print(f"Error saving conversation: {str(e)}")

    def load_conversation(self, filename: str):
        """Load conversation history from a file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.conversation_history = json.load(f)
            print(f"Conversation loaded from {filename}")
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            print(f"Error loading conversation: {str(e)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', default=MODEL, help='Specify the model to use')
    parser.add_argument('--host', default=HOST, help='Specify the Ollama host')
    args = parser.parse_args()
    target_model = args.model
    target_host = args.host
    # Check if selected is running and model is available
    try:
        client = ollama.Client(host=target_host)
        models = client.list()
        model_names = [model.model for model in models['models']]

        # Use selected model or fallback to available deepseek model
        if not any(target_model in name for name in model_names):
            # Look for any deepseek model
            deepseek_models = [name for name in model_names if 'deepseek' in name.lower()]
            if deepseek_models:
                target_model = deepseek_models[0]
                print(f"Using available model: {target_model}")
            else:
                print(f"❌ {target_model} model not found. Please pull one with: ollama pull {target_model}")
                return

        chat = LLMChat(target_model, target_host)
        chat.run_cli()

    except Exception as e:
        logger.error(f"{e}\n{traceback.format_exc()}")
        print(f"❌ Error connecting to Ollama: {str(e)}")
        print(f"Make sure Ollama is running and the {target_model} model is pulled.")
        print("You can start Ollama with: ollama serve")
        print(f"And pull the model with: ollama pull {target_model}")

if __name__ == "__main__":
    main()
