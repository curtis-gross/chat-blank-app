# Chat Blank App

## Architecture

```mermaid
graph TD
    Client[Browser / Client]
    Server[Python HTTP Server - server.py]
    GCS[(Google Cloud Storage - GCS)]
    LocalStorage[(Local Storage - backgrounds/)]

    Client -->|GET /?url=domain| Server
    Client -->|POST /api/upload| Server
    
    Server -->|1. Primary Fetch| GCS
    Server -->|2. Fallback Fetch| LocalStorage
    
    Server -->|1. Primary Upload| GCS
    Server -->|2. Fallback Upload| LocalStorage
```

## Running Locally

To run the application locally:

1. Make the script executable (if needed):
   ```bash
   chmod +x start_local.sh
   ```

2. Run the start script:
   ```bash
   ./start_local.sh
   ```

3. Open your browser to test:
   - [http://localhost:8080/?url=www.costco.com](http://localhost:8080/?url=www.costco.com)

