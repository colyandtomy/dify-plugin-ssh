from collections.abc import Generator
from typing import Any

import paramiko
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class SSHAssistantTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:

        # Get the parameters
        hostname = tool_parameters.get("host")
        port = int(tool_parameters.get("port", 22))
        username = tool_parameters.get("username")
        password = tool_parameters.get("password")
        command = tool_parameters.get("command")

        # Validate parameters
        if not hostname or not port or not username or not password or not command:
            raise ValueError("Missing required parameters")

        try:
            # Initialize the SSH client
            client = paramiko.SSHClient()
            client.load_system_host_keys()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

            # Connect to the server
            client.connect(
                hostname=hostname,
                port=port,
                username=username,
                password=password,
                timeout=10
            )

            stdin, stdout, stderr = client.exec_command(command, get_pty=True)
            if 'sudo' in command:
                stdin.write(password + '\n')
            stdin.flush()

            stdout_str = stdout.read().decode()

            client.close()

            yield self.create_text_message(stdout_str)

        except Exception as e:
            yield self.create_text_message("Error: " + str(e))
