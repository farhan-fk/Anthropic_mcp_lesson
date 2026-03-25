# MCP Chatbot Cheat Sheet

## Quick Start

### Running the Chatbot
```bash
python mcp_many_server_chatbot.py
```

Yes, the standard `python <code>.py` command works for this file!

## What Happens When You Run It

1. **Server Connection Phase**: The chatbot connects to all MCP servers defined in `server_config.json`:
   - `far_research_assistant` - Your custom research server
   - `filesystem` - File/directory operations
   - `fetch` - Web content retrieval
   - `memory` - Knowledge graph storage

2. **Interactive Chat**: You'll see:
   ```
   MCP Chatbot Started!
   Type your queries or 'quit' to exit.

   Query:
   ```

3. **Exit**: Type `quit` to cleanly shut down all servers

## Example Queries

### Research Papers
```
Query: search for papers about quantum computing
Query: get info about paper arxiv:2301.12345
```

### File Operations
```
Query: list all python files in the current directory
Query: read the contents of README.md
Query: create a new file called test.txt with hello world
```

### Web Fetch
```
Query: fetch https://api.github.com/zen
Query: get the content from https://example.com
```

### Memory/Knowledge Graph
```
Query: create an entity called "Python" with type "programming language"
Query: show me the knowledge graph
```

## Troubleshooting

### If a server fails to connect:
- Check `server_config.json` for correct paths
- Ensure required packages are installed:
  - `pip install mcp anthropic python-dotenv fastmcp`
  - `npm` must be available for `npx` commands
  - `uvx` must be available (part of `uv` package)

### If you get "API key not found":
- Create a `.env` file in the project directory
- Add: `ANTHROPIC_API_KEY=your_key_here`

### Common Issues:
- **Server timeout**: One of the servers in `server_config.json` may be misconfigured
- **Import errors**: Run `pip install -r requirements.txt` if available
- **Permission errors**: Make sure filesystem server has access to the specified directory

## Server Configuration

Edit `server_config.json` to add/remove servers:

```json
{
  "mcpServers": {
    "server_name": {
      "command": "python",
      "args": ["path/to/server.py"]
    }
  }
}
```

## Key Features

- **Multi-Server Support**: Connect to multiple MCP servers simultaneously
- **Tool Routing**: Automatically routes tool calls to the correct server
- **Async Operations**: Handles multiple concurrent operations efficiently
- **Clean Shutdown**: Properly closes all server connections on exit

## File Structure

```
mcp_many_server_chatbot.py    # Main chatbot file
server_config.json              # Server configuration
.env                            # API keys (create this)
mcp_project_far/               # Custom research server
```

## Quick Test

Test if everything works:
```bash
python mcp_many_server_chatbot.py
```

Then type:
```
list all available tools
quit
```

You should see 26 total tools from all 4 servers!
