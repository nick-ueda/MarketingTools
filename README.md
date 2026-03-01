# MarketingTools MCP Servers

## Adding MCP Servers to Claude Code

Run these commands to register the GA4 and YouTube MCP servers:

```bash
claude mcp add ga4-analytics -- /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 /Users/nickueda/Git/MarketingTools/ga4/server.py

claude mcp add youtube-analytics -- /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 /Users/nickueda/Git/MarketingTools/youtube/server.py
```

By default these are scoped to the project directory you run them from. To make them available globally, add `--scope user`:

```bash
claude mcp add ga4-analytics --scope user -- /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 /Users/nickueda/Git/MarketingTools/ga4/server.py

claude mcp add youtube-analytics --scope user -- /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 /Users/nickueda/Git/MarketingTools/youtube/server.py
```

Restart Claude Code after adding for the tools to become available.
