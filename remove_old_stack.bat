@echo off
rem Removes the old FastAPI / Ollama / ChromaDB code that Kordi no longer uses.
rem Run it from the project folder (the one that contains the kordi folder).
echo This will delete these folders and files if they exist:
echo   api  llm  rag  ingest  chroma_db  training  config.py  .env.example
echo Kordi itself (the kordi folder), frontend, data and tests are NOT touched.
set /p ok=Type YES to continue: 
if /i not "%ok%"=="YES" goto end
for %%d in (api llm rag ingest chroma_db training) do if exist %%d rmdir /s /q %%d
if exist config.py del config.py
if exist .env.example del .env.example
echo Done. Start Kordi with:  python -m kordi.web --port 9000
:end
