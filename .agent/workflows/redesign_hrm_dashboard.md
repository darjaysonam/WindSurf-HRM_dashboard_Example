---
description: Redesign HRM Dashboard to International Standard
---
1. **Initialize a fresh Vite frontend**
   ```bash
   npx -y create-vite@latest ./frontend --template vanilla
   ```
2. **Install backend dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Create a virtual environment (optional but recommended)**
   ```bash
   python -m venv venv && .\\venv\\Scripts\\activate
   ```
4. **Run database migrations**
   ```bash
   flask db upgrade
   ```
5. **Start the Flask dev server**
   // turbo
   ```bash
   flask run
   ```
6. **Start the Vite dev server**
   // turbo
   ```bash
   cd frontend && npm run dev
   ```
7. **Open Swagger UI** (auto‑generated OpenAPI) at `http://localhost:5000/api/docs`.
8. **Run the test suite**
   ```bash
   pytest
   ```
9. **Build Docker images** (optional)
   ```bash
   docker-compose build
   ```
10. **Deploy with Docker Compose** (optional)
    ```bash
    docker-compose up -d
    ```

*All steps that have the `// turbo` comment will be auto‑executed when you run the workflow via the assistant (safe to auto‑run).*
