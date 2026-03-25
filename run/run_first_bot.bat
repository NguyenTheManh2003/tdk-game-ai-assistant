@echo off
setlocal enabledelayedexpansion

cd /d %~dp0\..
call .venv\Scripts\activate

echo ===== FIRST SETUP =====

echo [0] Start Elasticsearch...
docker compose -f infra\docker-compose.yml up -d

echo Waiting for Elasticsearch...
:wait_es
curl -s http://localhost:9200 >nul
if errorlevel 1 (
    timeout /t 2 >nul
    goto wait_es
)
echo Elasticsearch is ready!

echo [1] Create Elasticsearch base alias/index if needed...
python -m infra.elasticsearch.init.create_index
if errorlevel 1 goto :error

echo [2] Ingest documents...
python -m scripts.ingest.ingest_documents
if errorlevel 1 goto :error

echo [3] Chunk documents...
python -m scripts.ingest.chunk_documents
if errorlevel 1 goto :error

echo [4] Embed documents...
python -m scripts.ingest.embed_documents
if errorlevel 1 goto :error

echo [5] Create NEW versioned index...
echo Example: game_knowledge_20260325_101500
for /f "delims=" %%i in ('python -m scripts.create_versioned_index') do set NEW_INDEX=%%i

echo New index: %NEW_INDEX%

echo [6] Index documents into NEW index...
echo Bot chua dung index nay ngay, dang nap data vao index moi
python -m scripts.index.index_documents --index %NEW_INDEX%
if errorlevel 1 goto :error

echo [7] Switch alias to NEW index...
echo Example: game_knowledge_alias -> %NEW_INDEX%
python -m scripts.switch_alias --index %NEW_INDEX%
if errorlevel 1 goto :error

echo [8] Check index status...
python -m scripts.index.check_index_status
if errorlevel 1 goto :error

echo [9] Start bot...
python main.py
goto :end

:error
echo.
echo Pipeline loi. Dung lai de kiem tra.
pause

:end
endlocal