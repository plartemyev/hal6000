import logging
import os
import traceback
from typing import Dict, Any, List


logger = logging.getLogger(__name__)


class Tools:
    @staticmethod
    def list_directory(path: str = ".") -> str:
        """List contents of current directory"""
        if not path:
            # Handle for cases when model has provided an empty string.
            path = "."
        try:
            items = os.listdir(path)
            result = f"Contents of directory '{path}':\n"
            for item in items:
                item_path = os.path.join(path, item)
                if os.path.isdir(item_path):
                    result += f"📁 {item}/\n"
                else:
                    result += f"📄 {item}\n"
            return result
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            return f"Error listing directory: {str(e)}"

    @staticmethod
    def read_file(path: str) -> str:
        """Read contents of a file"""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"Contents of file '{path}':\n{content}"
        except FileNotFoundError:
            return f"Error: File '{path}' not found"
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            return f"Error reading file: {str(e)}"

    @staticmethod
    def write_file(path: str, content: str) -> str:
        """Write content to a file"""
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)

            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"Successfully wrote to file '{path}'"
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            return f"Error writing file: {str(e)}"

    @staticmethod
    def get_tools() -> List[Dict[str, Any]]:
        """Define available tools for the model"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "list_directory",
                    "description": "List contents of current directory or specified path",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string",
                                "description": "Directory path to list (default: current directory)"
                            }
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read contents of a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string",
                                "description": "Path to the file to read"
                            }
                        },
                        "required": ["path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "write_file",
                    "description": "Write content to a file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {
                                "type": "string",
                                "description": "Path to the file to write"
                            },
                            "content": {
                                "type": "string",
                                "description": "Content to write to the file"
                            }
                        },
                        "required": ["path", "content"]
                    }
                }
            }
        ]

    def execute_tool(self, tool_call: Dict[str, Any]) -> str:
        """Execute a tool call and return the result"""
        function_name = tool_call['function']['name']
        arguments = tool_call['function']['arguments']

        if function_name == 'list_directory':
            path = arguments.get('path', '.')
            return self.list_directory(path)
        elif function_name == 'read_file':
            return self.read_file(arguments['path'])
        elif function_name == 'write_file':
            return self.write_file(arguments['path'], arguments['content'])
        else:
            return f"Unknown tool: {function_name}"
