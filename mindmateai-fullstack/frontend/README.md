# MindMateAI · Happy Path frontend

A React landing page and working student check-in for the classroom demo. See [HAPPY_PATH.md](../HAPPY_PATH.md) for the walkthrough, database schema and API contract. The production MindMateAI site is separate; this demo runs locally without any account or API key.

## Development with Vite

For the combined build served by FastAPI, see the [root README](../README.md).

1. In the sibling [backend/](../backend/) directory, follow its README to start FastAPI at `http://127.0.0.1:8000`. Swagger UI is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
2. In this `frontend/` directory, with Node.js 22.12 or newer:

   ```bash
   npm ci
   npm run dev
   ```

3. Open [http://localhost:5173](http://localhost:5173). Click **Start a check-in** → **Exam stress** → **Get my exercise**. Refresh and use **Reopen last check-in** to confirm the record can be read back.

Vite forwards browser `/api/*` requests to FastAPI. If the backend is listening on another local port, create a local `.env` file with `BACKEND_ORIGIN=http://127.0.0.1:8001` and restart Vite.

`npm run build` creates the production frontend bundle, and `npm run preview` serves it locally with the same proxy at [http://localhost:4173](http://localhost:4173). For any independent static deployment, configure a same-origin `/api` proxy or set `VITE_API_BASE` at build time to a backend you control with appropriate CORS. This classroom backend is local-only by design.
