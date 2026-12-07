Kordi for Windows
=================

1. Extract this ZIP to a folder.
2. Double-click Kordi.exe.
3. Kordi opens in your default browser. Keep the console window open while
   chatting; closing it stops the local server.

This package includes Kordi's approved local knowledge text. It runs the
chatbot on this computer and does not require Python, an internet connection,
or an external AI service.

If Windows Smart App Control blocks the unsigned Kordi.exe, do not disable
Smart App Control. Install Python 3.10 or later from python.org, then double-
click Start Kordi.bat instead. This fallback runs the included source using
Python and still needs the console window left open while chatting.

Do not open frontend/prototype/index.html directly to start the chat. It is
only the interface and needs the local service to search the included data.
Kordi.exe or Start Kordi.bat starts that service.
