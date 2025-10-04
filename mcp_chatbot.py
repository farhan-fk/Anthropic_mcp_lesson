# In this code we create a chatbot that connects to the MCP server and interacts with it using tools.
# We use asyncio to handle asynchronous operations and nest_asyncio to allow nested event loops.
# We established a client session with the MCP server over stdio and list available tools.
# The chatbot processes user queries, invokes tools on the server as needed, and displays responses.

from dotenv import load_dotenv
from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from typing import List
import asyncio
import nest_asyncio

nest_asyncio.apply()

load_dotenv()

class MCP_ChatBot:

    def __init__(self):
        # Initialize session and client objects
        self.session: ClientSession = None
        self.anthropic = Anthropic()
        self.available_tools: List[dict] = []

    async def process_query(self, query):
        messages = [{'role':'user', 'content':query}]
        response = self.anthropic.messages.create(max_tokens = 2024,
                                      model = 'claude-3-7-sonnet-20250219', 
                                      tools = self.available_tools, # tools exposed to the LLM
                                      messages = messages)
        process_query = True
        while process_query:
            assistant_content = []
            for content in response.content:
                if content.type =='text':
                    print(content.text)
                    assistant_content.append(content)
                    if(len(response.content) == 1):
                        process_query= False
                elif content.type == 'tool_use':
                    assistant_content.append(content)
                    messages.append({'role':'assistant', 'content':assistant_content})
                    tool_id = content.id
                    tool_args = content.input
                    tool_name = content.name
    
                    print(f"Calling tool {tool_name} with args {tool_args}")
                    
                    # Call a tool
                    #result = execute_tool(tool_name, tool_args): not anymore needed
                    # tool invocation through the client session
                    result = await self.session.call_tool(tool_name, arguments=tool_args)
                    messages.append({"role": "user", 
                                      "content": [
                                          {
                                              "type": "tool_result",
                                              "tool_use_id":tool_id,
                                              "content": result.content
                                          }
                                      ]
                                    })
                    response = self.anthropic.messages.create(max_tokens = 2024,
                                      model = 'claude-3-7-sonnet-20250219', 
                                      tools = self.available_tools,
                                      messages = messages) 
                    
                    if(len(response.content) == 1 and response.content[0].type == "text"):
                        print(response.content[0].text)
                        process_query= False

    
    
    async def chat_loop(self):
        """Run an interactive chat loop"""
        print("\nMCP Chatbot Started!")
        print("Type your queries or 'quit' to exit.")
        
        while True:
            try:
                query = input("\nQuery: ").strip()
        
                if query.lower() == 'quit':
                    break
                    
                await self.process_query(query)
                print("\n")
                    
            except Exception as e:
                print(f"\nError: {str(e)}")
    
    async def connect_to_server_and_run(self):
        """
        Establishes a client connection to the MCP server and runs the chat loop.

        Steps for establishing the client and session:

        1. CREATE SERVER PARAMETERS:
           - Define StdioServerParameters to configure how to launch the server process
           - Specify the command (Python executable) and arguments (server script path)
           - Optionally provide environment variables

        2. ESTABLISH STDIO CLIENT:
           - Use stdio_client context manager to create read/write streams
           - This launches the server process and establishes bidirectional communication
           - The context manager ensures proper cleanup when done

        3. CREATE CLIENT SESSION:
           - Use ClientSession context manager with the read/write streams
           - This creates a session object for interacting with the server
           - The session handles the MCP protocol communication

        4. INITIALIZE THE SESSION:
           - Call session.initialize() to perform the MCP handshake
           - This establishes the connection and negotiates capabilities

        5. DISCOVER AVAILABLE TOOLS:
           - Call session.list_tools() to retrieve all tools exposed by the server
           - Convert the tools to the format expected by Anthropic's API
           - Store the tools for use in LLM interactions

        6. START INTERACTION:
           - Begin the chat loop to process user queries
        """
        # Step 1: Create server parameters for stdio connection
        server_params = StdioServerParameters(
            command="python",  # Executable
            args=["mcp_project_far/research_server.py"],  # Path to server file
            env=None,  # Optional environment variables
        )

        # Step 2: Establish stdio client (launches server and creates communication streams)
        async with stdio_client(server_params) as (read, write):

            # Step 3: Create client session with the read/write streams
            async with ClientSession(read, write) as session:
                self.session = session

                # Step 4: Initialize the connection (MCP handshake)
                await session.initialize()

                # Step 5: Discover available tools from the server
                response = await session.list_tools()

                tools = response.tools
                print("\nConnected to server with tools:", [tool.name for tool in tools])

                # Convert tools to Anthropic API format
                self.available_tools = [{
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.inputSchema
                } for tool in response.tools]

                # Step 6: Start the interactive chat loop
                await self.chat_loop()


async def main():
    chatbot = MCP_ChatBot()
    await chatbot.connect_to_server_and_run()
  

if __name__ == "__main__":
    asyncio.run(main())