"""T-5275 (child repos of T-4330): four fixture repos for every test that reads a project it does not own: pyapi (a
Python web API), nodeq (a Node worker queue), gocli (a Go command line) and webapp (a web app with pages, its own
DESIGN.md and a start command). Each is built in a folder the caller names, from nothing: none holds a Sampo file (no
.sampo, no task, no brief), so a figure drawn from one can only carry what the project is."""
import json
import os


def write(root, rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def pyapi(root):
    """A Python web API: FastAPI routes, Celery tasks and their callers, SQL models, compose, CI, pytest."""
    write(root, "requirements.txt", "fastapi\nuvicorn\npsycopg2-binary\nredis\ncelery\n")
    write(root, "app/main.py", 'from fastapi import FastAPI\nfrom app.tasks import process_order, send_email\n\napp = FastAPI()\n\n\n'
                               '@app.get("/orders")\ndef list_orders():\n    return []\n\n\n@app.post("/orders")\n'
                               'def add_order(body: dict):\n    process_order.delay(body["id"])\n    send_email.delay(body["to"])\n'
                               '    return {"ok": True}\n\n\n@app.get("/api/health")\ndef health():\n    return {"ok": True}\n')
    write(root, "app/tasks.py", 'from celery import Celery\n\ncelery_app = Celery("shop", broker="redis://redis:6379/0")\n\n\n'
                                '@celery_app.task\ndef process_order(order_id):\n    return order_id\n\n\n@celery_app.task\n'
                                'def send_email(address):\n    return address\n\n\n@celery_app.task\ndef nightly_report():\n'
                                '    return 1\n')
    write(root, "app/models.py", 'from sqlalchemy import Column, Integer, String\nfrom sqlalchemy.orm import declarative_base\n\n'
                                 'Base = declarative_base()\n\n\nclass Order(Base):\n    __tablename__ = "orders"\n'
                                 '    id = Column(Integer, primary_key=True)\n    status = Column(String)\n')
    write(root, "migrations/0001_init.sql", "CREATE TABLE orders (id integer primary key, status text);\n")
    write(root, "docker-compose.yml", "services:\n  api:\n    build: .\n    ports:\n      - \"8000:8000\"\n    depends_on:\n"
                                      "      - db\n      - redis\n  db:\n    image: postgres:16\n    environment:\n"
                                      "      POSTGRES_DB: shop\n  redis:\n    image: redis:7\n  worker:\n    build: .\n"
                                      "    command: celery -A app.tasks worker\n")
    write(root, "Dockerfile", "FROM python:3.12\nCOPY . /srv\nCMD [\"uvicorn\", \"app.main:app\"]\n")
    write(root, ".github/workflows/ci.yml", "name: ci\non: [push]\njobs:\n  lint:\n    runs-on: ubuntu-latest\n    steps:\n"
                                            "      - uses: actions/checkout@v4\n  test:\n    runs-on: ubuntu-latest\n"
                                            "    needs: lint\n    steps:\n      - run: pytest\n  build:\n"
                                            "    runs-on: ubuntu-latest\n    steps:\n      - run: docker build .\n"
                                            "  deploy:\n    runs-on: ubuntu-latest\n    steps:\n      - run: ./ship.sh\n")
    write(root, "tests/test_api.py", "def test_list():\n    assert 1\n\n\ndef test_add():\n    assert 1\n\n\n"
                                     "def test_health():\n    assert 1\n")
    write(root, "tests/test_tasks.py", "def test_process():\n    assert 1\n\n\nasync def test_send():\n    assert 1\n")


def nodeq(root):
    """A Node worker queue: BullMQ queue, producers, a worker, cron jobs, compose with redis and mongo, node --test."""
    write(root, "package.json", json.dumps({"name": "mailer", "version": "1.0.0", "main": "src/worker.js",
                                            "scripts": {"start": "node src/worker.js", "test": "node --test"},
                                            "dependencies": {"bullmq": "^5", "redis": "^4", "mongodb": "^6",
                                                             "node-cron": "^3"}}))
    write(root, "src/queue.js", "const { Queue } = require('bullmq');\nconst connection = { host: 'redis', port: 6379 };\n"
                                "const emails = new Queue('emails', { connection });\nmodule.exports = { emails };\n")
    write(root, "src/producer.js", "const { emails } = require('./queue');\n\nasync function signup(user) {\n"
                                   "  await emails.add('welcome', { id: user.id });\n  await emails.add('digest', { id: user.id });\n}\n\n"
                                   "async function resend(user) {\n  await emails.add('welcome', { id: user.id });\n}\n"
                                   "module.exports = { signup, resend };\n")
    write(root, "src/worker.js", "const { Worker } = require('bullmq');\nconst connection = { host: 'redis', port: 6379 };\n\n"
                                 "new Worker('emails', async (job) => {\n  console.log(job.name);\n}, { connection });\n")
    write(root, "src/cron.js", "const cron = require('node-cron');\n\ncron.schedule('0 * * * *', cleanup);\n"
                               "cron.schedule('0 9 * * 1', weeklyDigest);\n")
    write(root, "docker-compose.yml", "services:\n  redis:\n    image: redis:7\n  mongo:\n    image: mongo:7\n    volumes:\n"
                                      "      - data:/data/db\n  worker:\n    build: .\n    command: node src/worker.js\n")
    write(root, "Dockerfile", "FROM node:20\nCOPY . /srv\nCMD [\"node\", \"src/worker.js\"]\n")
    write(root, "test/worker.test.js", "const test = require('node:test');\n\ntest('sends a welcome', () => {});\n"
                                       "test('batches a digest', () => {});\nit('retries', () => {});\n")


def gocli(root):
    """A Go CLI: cobra commands, an internal store package, a release workflow, go test, a one-stage Dockerfile."""
    write(root, "go.mod", "module example.com/greet\n\ngo 1.22\n\nrequire (\n\tgithub.com/spf13/cobra v1.8.0\n"
                          "\tmodernc.org/sqlite v1.29.0\n)\n")
    write(root, "main.go", "package main\n\nimport \"example.com/greet/cmd\"\n\nfunc main() {\n\tcmd.Execute()\n}\n")
    write(root, "cmd/root.go", "package cmd\n\nimport \"github.com/spf13/cobra\"\n\nvar rootCmd = &cobra.Command{\n"
                               "\tUse:   \"greet\",\n\tShort: \"say hello\",\n}\n\nfunc Execute() { rootCmd.Execute() }\n")
    write(root, "cmd/serve.go", "package cmd\n\nimport \"github.com/spf13/cobra\"\n\nvar serveCmd = &cobra.Command{\n"
                                "\tUse:   \"serve [addr]\",\n\tShort: \"serve over http\",\n}\n")
    write(root, "cmd/build.go", "package cmd\n\nimport \"github.com/spf13/cobra\"\n\nvar buildCmd = &cobra.Command{\n"
                                "\tUse:   \"build\",\n\tShort: \"build the site\",\n}\n")
    write(root, "internal/store/store.go", "package store\n\nimport \"database/sql\"\n\ntype Store struct {\n\tdb *sql.DB\n}\n\n"
                                           "func Open(path string) (*Store, error) {\n\treturn &Store{}, nil\n}\n")
    write(root, "main_test.go", "package main\n\nimport \"testing\"\n\nfunc TestMain(t *testing.T) {}\n")
    write(root, "cmd/serve_test.go", "package cmd\n\nimport \"testing\"\n\nfunc TestServe(t *testing.T) {}\n\n"
                                     "func TestServeAddr(t *testing.T) {}\n")
    write(root, ".github/workflows/release.yml", "name: release\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n"
                                                 "    steps:\n      - run: go test ./...\n  build:\n    runs-on: ubuntu-latest\n"
                                                 "    steps:\n      - run: go build\n  release:\n    runs-on: ubuntu-latest\n"
                                                 "    steps:\n      - run: gh release create\n")
    write(root, "Dockerfile", "FROM golang:1.22\nCOPY . /src\nRUN go build -o /greet\n")




DESIGN = ("# DESIGN.md: pixelmart\n\n## Tokens\n\n| Token | Kind | Light | Dark | Source |\n|---|---|---|---|---|\n"
          "| `--bg` | colour | `#fbf7f0` #fbf7f0 | `#16120f` #16120f | x |\n"
          "| `--text` | colour | `#2a1d12` #2a1d12 | `#f4ebdd` #f4ebdd | x |\n"
          "| `--accent` | colour | `#b4390f` #b4390f | `#ff8a5b` #ff8a5b | x |\n"
          "| `--ok` | colour | `#1f7a3d` #1f7a3d | `#5fd38a` #5fd38a | x |\n")


def webapp(root):
    """A small web shop: file-routed pages, an API route, its own DESIGN.md and an npm start script."""
    write(root, "package.json", json.dumps({"name": "pixelmart", "version": "0.3.0",
                                            "scripts": {"dev": "next dev -p 3000", "build": "next build", "test": "vitest run"},
                                            "dependencies": {"next": "^14", "react": "^18", "react-dom": "^18"}}))
    write(root, "DESIGN.md", DESIGN)
    write(root, "pages/index.tsx", "export default function Home() {\n  return <main><h1>Pixelmart</h1></main>;\n}\n")
    write(root, "pages/cart.tsx", "export default function Cart() {\n  return <main><h1>Your cart</h1></main>;\n}\n")
    write(root, "pages/orders.tsx", "export default function Orders() {\n  return <main><h1>Orders</h1></main>;\n}\n")
    write(root, "pages/api/items.ts", "export default function handler(req, res) {\n  res.json([]);\n}\n")
    write(root, "styles/app.css", ":root {\n  --bg: #fbf7f0;\n  --text: #2a1d12;\n  --accent: #b4390f;\n}\n"
                                 "body { background: var(--bg); color: var(--text); }\n")
    write(root, "tests/cart.test.ts", "import { test } from 'vitest';\n\ntest('adds an item', () => {});\n")


FIXTURES = {"pyapi": pyapi, "nodeq": nodeq, "gocli": gocli, "webapp": webapp}


def build(name, parent):
    """The fixture `name` as a new folder under `parent`; its path."""
    root = os.path.join(parent, name)
    os.makedirs(root)
    FIXTURES[name](root)
    return root
