<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

This is a Python GUI application for collecting artist data for LLM training purposes. The application uses:

- tkinter for the GUI interface
- requests and beautifulsoup4 for web scraping
- wikipedia-api for Wikipedia content
- Various music APIs for discography data

Key considerations:
- Always respect robots.txt and rate limiting when scraping
- Include proper error handling for network requests
- Format output data appropriately for LLM training
- Use ethical scraping practices with delays between requests
- Handle edge cases like missing data gracefully
