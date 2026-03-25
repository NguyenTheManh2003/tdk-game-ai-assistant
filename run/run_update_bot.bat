@echo off
setlocal enabledelayedexpansion

cd /d %~dp0\..
call .venv\Scripts\activate

echo ===== UPDATE DATA PIPELINE =====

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

echo [1] Ingest documents...
python -m scripts.ingest.ingest_documents
if errorlevel 1 goto :error

echo [2] Chunk documents...
python -m scripts.ingest.chunk_documents
if errorlevel 1 goto :error

echo [3] Embed documents...
python -m scripts.ingest.embed_documents
if errorlevel 1 goto :error

echo [4] Create NEW versioned index...
for /f "delims=" %%i in ('python -m scripts.create_versioned_index') do set NEW_INDEX=%%i

echo New index: %NEW_INDEX%

echo [5] Index documents into NEW index...
python -m scripts.index.index_documents --index %NEW_INDEX%
if errorlevel 1 goto :error

echo [6] Switch alias to NEW index...
python -m scripts.switch_alias --index %NEW_INDEX%
if errorlevel 1 goto :error

echo [7] Check index status...
python -m scripts.index.check_index_status
if errorlevel 1 goto :error

echo [8] Start bot...
python main.py
goto :end

:error
echo.
echo Pipeline loi. Dung lai de kiem tra.
pause

:end
endlocal