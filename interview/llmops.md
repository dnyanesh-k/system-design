# MLOps & Production RAG Notes

## Table of Contents
1. [LLMOps Foundations & Environment Setup](#1-llmops-foundation-and-env-setup)
2. [Docker 1](#2-docker-1)
3. [LiteLLM Fateway](#3-litellm-gateway)
4. [MLflow](#4-mlflow)
---

## 1. LLMOps Foundations & Environment Setup

### LLMOps Responsibilties:
1. What to ship?
- prompts, retrieval indexes, adapters and config around a foundation model

2. How you test?
- Evaluation suites: golden datasets, LLMas-judge, red-teaming

3. What triggers change?
- Prompt edits, model swaps, retrieval changes

4. Cost and speed
- Per-token cost, time to first token, caching, budgets

5. Main risks 
- Hallucination, prompt injection, data leakage

### Prompts and Configurations as Code (PaaC, CaaC)
#### Why version prompts in Git?
- Every change has an author, a diff and a reason
- Reviewers catch risky edits before release
- Rollback is one revert away
- Evaluation results can be tied to a version
- e.g. system.v1.yaml, rag_answer.v1.yaml

## 2. Docker
### What is Docker?
- Docker is an open-source platform for building, shipping and running applications as containers: portable packages that hold an app and everything it needs to run.

### WHAT DOCKER IS NOT?
- Not a virtual machine: it shares the host kernel
- Not only a tool: it is also an image format and an ecosystem

- The Open Container Initiative (OCI) defines image and runtime formats, so images work across compatible tools.
- Docker was released as open source in 2013 and made containers easy to build, share and run. 

**Runs where?** - Native on Linux. On macOS and Windows, Docker Desktop runs containers in a lightweight Linux VM.

### Docker Workflow: build, ship and run
1. Build: (`Dockerfile to image`)
**- Docker image build**
- Turn your code, dependencies and a Dockerfile into an image.
- e.g. Package the FastAPI LLM app and its Python packages.

2. Ship: (`image to registry`)
**- Docker image pull/push**
- Store the image in a registry and tag it so others can pull it
- e.g. Publish llmops-rag:0.1.0 to a registry (`dockerhub`, `AWS ecr`)

3. Run (`image to container`)
**- Docker conatiner run**
- Start containers from the image on any machine with Docker
- e.g. Run the API on a laptop, in CI or on Kubernetes.

### Docker Ecosystem:
#### 1. Docker Engine - exposes REST APIs
- The background service (`dockerd`) that builds images and runs containers.
- In Docker, the daemon is the central management engine running on your host machine. It listens for API requests (like docker run or docker stop) and manages images, networks, storage, and container lifecycles.

#### 2. Docker CLI
- The docker command you type. It talks to the Engine through an API.

#### 3. Docker Desktop
- An app for macOS and Windows that bundles the Engine, CLI and a graphical dashboard.

#### 4. Docker Hub
- The best-known public registry for images, including official base images such as python

#### 5. Docker Compose
- Defines and runs multi-container applications from one YAML file

#### 6. BuildKit
- The build engine behind docker build, with smarter caching and parallel steps.

### How containers work?
1. Namespaces(What the process can see):
- Isolation
- 1. Isolates the container's view of the system across PID (processes), NET (IPs/ports), MNT (filesystem mounts), UTS (hostname), IPC (inter-process communication), and USER (mapping container root to an unprivileged host user).


2. Control groups (cgroups)(What the process can use):
- Resource Limits
- Caps CPU, memory, and I/O at the kernel level so one container cannot starve others. Hitting a CPU limit causes throttling; exceeding a memory limit triggers the OOM Killer to terminate the process.

3. Layered filesystem
- File Layers
- Stacks read-only image layers with a thin writable container layer on top using Copy-on-Write (CoW)—any modified file is copied up to the writable layer before editing, and deleted files are masked with "whiteout" files.

#### What happens when you type `docker run`?
- `docker cli` ==> `dockerd` ==> `containerd` ==> `runc` ==> `your process`

**• docker cli:** Translates your command into a REST API call sent over `/var/run/docker.sock`.
**• dockerd:** Pulls images, sets up volumes/networking, and delegates execution to containerd via gRPC.
**• containerd:** Manages the container lifecycle and spawns a lightweight containerd-shim per container to hold open STDIN/STDOUT and report exit codes (allowing daemons to restart without killing running containers).
**• runc:** Invoked by the shim; uses Linux syscalls (clone(), pivot_root()) to set up namespaces, cgroups, and OverlayFS, launches your app, and then exits.
**• your process:** Runs as PID 1 inside its isolated environment, supervised only by the lightweight shim.

> Note : you can update, reconfigure, or restart the Docker background engine (dockerd) while your containers stay online and running without downtime.


#### How "Live Restore" Works

- Normally, when you restart the Docker daemon (`systemctl restart docker`), it shuts down all running containers first, causing application downtime.

- Enabling Live Restore decouples the container runtime from the management engine:

- Separate processes. Docker delegates the actual execution of a container to lower-level components (containerd and runc).

- Uninterrupted execution. With Live Restore active, dockerd can stop and restart for upgrades or configuration changes while containerd keeps the containers alive. Once dockerd comes back online, it seamlessly reconnects to those running containers.

- How to Enable It?
You can turn this feature on by adding `"live-restore": true` to your Docker configuration file (`/etc/docker/daemon.json`)
- After saving the file, reload the daemon configuration (systemctl reload docker) so it takes effect without stopping your current containers.

```ASCII
+-------------------------------------------------------------------+

|                        HOST OPERATING SYSTEM                      |
|                                                                   |
|  +-------------------------------------------------------------+  |
|  |  1. DOCKER DAEMON (dockerd)                                 |  |
|  |     - Role: API server, image builds, networking, volumes   |  |
|  |     - Live Restore State: Can stop/restart independently    |  |
|  +------------------------------+------------------------------+  |
|                                 | (gRPC over Unix Socket)         |
|                                 v                                 |
|  +-------------------------------------------------------------+  |
|  |  2. CONTAINERD DAEMON (containerd)                          |  |
|  |     - Role: High-level runtime, image pull/push, lifecycle  |  |
|  |     - Live Restore State: Remains running or reconnects     |  |
|  +------------------------------+------------------------------+  |
|                                 | (Spawns & decouples)            |
|                                 v                                 |
|  +-------------------------------------------------------------+  |
|  |  3. SHIM PROCESS (containerd-shim-runc-v2)                  |  |
|  |     - Role: Keeps STDIO open, reports exit codes to parent  |  |
|  |     - Live Restore State: STAYS ALIVE (Parent = PID 1)      |  |
|  +------------------------------+------------------------------+  |
|                                 | (Monitors)                      |
|                                 v                                 |
|  +-------------------------------------------------------------+  |
|  |  4. RUNNING CONTAINER (App Process, e.g., Nginx / Node.js)  |  |
|  |     - Initialized by: runc (OCI runtime, exits right after) |  |
|  |     - Live Restore State: UNINTERRUPTED (Zero downtime)     |  |
|  +-------------------------------------------------------------+  |
|                                                                   |
+-------------------------------------------------------------------+
```

### Docker vocabulary

| Term | Meaning |
| :--- | :--- |
| **Dockerfile** | A text file of instructions for building an image |
| **Image** | A read-only template used to create containers |
| **Container** | A running or stopped instance of an image |
| **Layer** | One cached, read-only step in an image |
| **Registry** | A service that stores and serves images, such as Docker Hub or GHCR |
| **Tag** | A label on an image version, such as `0.1.0` |
| **Volume** | Storage that outlives a container  |
| **Build context** | The files sent to the daemon during a build; trimmed by `.dockerignore` |

> However, when you need multiple Dockerfiles in the same folder (for example, for different environments), the standard convention is to use the .Dockerfile or .dockerfile extension (e.g., dev.Dockerfile, prod.Dockerfile).

### What happens when you run a container

1. **You run the command**
   * You execute `docker run hello-world`.
   * The Docker CLI sends the request to the Docker daemon (`dockerd`).

2. **The daemon checks locally**
   * It searches for the `hello-world` image in your local image store.

3. **It pulls if missing**
   * If not found locally, the daemon downloads the image from a registry (**Docker Hub** by default).

4. **It creates and starts a container**
   * A new container is created from the image with its own thin **writable layer** on top of the read-only image layers.
   * The container's default program starts running.

5. **Output returns, container exits**
   * The program output streams back to your terminal.
   * Once the process finishes, the container stops. You can verify this by running `docker ps -a`.

### Why Containers for LLM Apps

#### The "Works on My Machine" Problem in AI/LLM Stacks

* **Python & Dependency Hell:** LLM ecosystems move fast. Pinning exact versions of `torch`, `transformers`, `vllm`, `langchain`, or `pydantic` alongside conflicting transitive dependencies breaks easily across bare-metal environments.

* **System & Native Library Mismatches:** Inference engines, vector indexers, and document parsers rely on OS-level binaries and GPU toolkits (`CUDA`, `cuDNN`, `gcc`, `ffmpeg`, `tesseract`, `poppler`) that frequently mismatch between developer laptops (macOS/Windows) and Linux production servers.

* **Environment & Configuration Drift:** Subtle differences in environment variables, OS-level SSL certificates, or local file paths across local dev, CI runners, and production nodes lead to silent failures or runtime crashes.

* **High Onboarding Friction:** Manually configuring local CUDA toolkits, virtual environments, and system dependencies slows down new engineers and wastes cycles debugging environment issues instead of shipping features.

#### Core Value Proposition for LLMOps

* **Reproducible Artifacts:** An immutable OCI image guarantees that the exact same Python runtime, model-serving dependencies, and system libraries execute identically from local testing to production.

* **Cross-Platform Portability:** Package once and deploy anywhere—whether running locally via Docker/Compose, testing in CI pipelines, or scaling across cloud-managed Kubernetes clusters.

* **Strict Dependency Isolation:** Decouples heavy ML/LLM runtimes (e.g., an embedding service vs. an agentic orchestrator) so conflicting library versions never collide on the same host.

* **Fast Startup & Resource Efficiency:** Shares the host OS kernel without hypervisor overhead, enabling rapid container spin-up and high-density pod scheduling on expensive GPU/CPU nodes.

#### The Foundational Unit of Delivery

Every downstream LLMOps orchestration and deployment tool consumes the container image as its atomic unit of work:

* **Local Multi-Service Dev:** Docker Compose (e.g., spinning up FastAPI + pgvector + Redis locally)

* **CI/CD & Artifact Promotion:** Jenkins / GitHub Actions (building, vulnerability scanning, and pushing immutable image tags)

* **Packaging & Release Management:** Helm (templating image tags and resource limits across environments)

* **Orchestration & Model Serving:** Kubernetes & KServe (scheduling pods, managing HPA autoscaling, and serving inference endpoints)

### Containers vs. Virtual Machines

#### Virtual Machines (Hardware-Level Virtualization)

```text
+-----------------------+   +-----------------------+

|         App A         |   |         App B         |
+-----------------------+   +-----------------------+

|      Libraries A      |   |      Libraries B      |
+-----------------------+   +-----------------------+

|      Guest OS A       |   |      Guest OS B       |
+-----------------------+   +-----------------------+

|                    Hypervisor                     |
+---------------------------------------------------+

|             Host Operating System                 |
+---------------------------------------------------+

|                     Hardware                      |
+---------------------------------------------------+
```

#### Containers (OS-Level Virtualization)

```text
+-----------------------+   +-----------------------+

|         App A         |   |         App B         |
+-----------------------+   +-----------------------+

|      Libraries A      |   |      Libraries B      |
+-----------------------+---+-----------------------+

|   *No Guest OS: Containers share the Host Kernel* |
+---------------------------------------------------+

|         Container Runtime (Docker Engine)         |
+---------------------------------------------------+

|             Host Operating System                 |
+---------------------------------------------------+

|                     Hardware                      |
+---------------------------------------------------+
```
### Containers vs. VMs: The Trade-Offs

| Dimension | Virtual Machine (VM) | Container |
| :--- | :--- | :--- |
| **What it packages** | A full guest operating system plus the application and its dependencies | The application, runtime, and its libraries only |
| **Typical size** | Gigabytes (GBs) | Tens to hundreds of megabytes (MBs) *(Note: LLM/CUDA images can reach multi-GBs)* |
| **Startup time** | Minutes (full OS boot sequence) | Seconds or milliseconds (process startup) |
| **Isolation** | Strong hardware-level isolation with a separate kernel per VM | Process-level isolation (namespaces & cgroups), sharing the host OS kernel |
| **Density** | Fewer instances per physical host due to guest OS overhead | High density; many more workloads per host |
| **Best for** | Multi-OS environments, untrusted multi-tenant workloads, strict security boundaries | Packaging, CI/CD portability, and rapidly scaling microservices or inference endpoints |


### How Docker Works

#### Client-Server Architecture Diagram

```text
+-----------------------------------+

|           Docker Client           |
|  CLI: build, run, pull, push      |
+-----------------------------------+
                  |
                  | REST API (Unix Socket / TCP)
                  v
+-------------------------------------------------------------------+

|                            DOCKER HOST                            |
|                                                                   |
|  +-------------------------------------------------------------+  |
|  |                  Docker Daemon (dockerd)                    |  |
|  |         Builds images, manages container lifecycle          |  |
|  +-------------------------------------------------------------+  |
|        |                        |                       |         |
|        | builds / pulls         | instantiates          | mounts  |
|        v                        v                       v         |
|  +-----------+           +-------------+         +-------------+  |
|  |  Images   | --------> | Containers  |         |  Networks   |  |
|  | Read-only |  creates  |  Running    |         | & Volumes   |  |
|  | templates |           |  instances  |         |             |  |
|  +-----------+           +-------------+         +-------------+  |
|        ^                                                          |
+--------|----------------------------------------------------------+
         |
         | API (pull / push)
         v
+-----------------------------------+

|        Container Registry         |
|   Docker Hub, GHCR, AWS ECR, etc. |
+-----------------------------------+
```

#### Component Breakdown

* **Docker Client (`docker` CLI):** The user-facing interface that translates commands (`docker build`, `docker run`, `docker pull`, `docker push`) into REST API calls sent to the Docker daemon. Can communicate with a local or remote daemon.

* **Docker Daemon (`dockerd`):** The background service running on the Docker host that listens for API requests and manages core objects—delegating low-level container execution to `containerd` and `runc`.

* **Images:** Immutable, read-only layered templates containing the base OS userland, Python/CUDA runtimes, dependencies, and application code.

* **Containers:** Runnable, isolated instances of an image with a thin writable layer on top, managed via Linux namespaces and cgroups.

* **Networks & Volumes:** Subsystems managed by `dockerd` for inter-container communication (bridge/host/overlay networks) and persistent storage outside the ephemeral container filesystem (critical for caching Hugging Face model weights locally).

* **Container Registry:** Remote artifact repositories (e.g., Docker Hub, GitHub Container Registry, AWS ECR) used to store, version, and distribute immutable images across CI/CD pipelines and Kubernetes clusters.

### Images, Layers, and Containers

#### Union Filesystem & Layer Stack Diagram

```text
+-------------------------------------------------------------------+

|                  Container Layer (Read-Write)                     |
|         Runtime logs, temp files, cache (ephemeral state)         |
+===================================================================+  <-- Copy-on-Write (CoW) boundary

|  Layer 5: COPY app/ ./app/                (Read-Only)             |
+-------------------------------------------------------------------+

|  Layer 4: RUN pip install -r reqs.txt     (Read-Only)             |
+-------------------------------------------------------------------+

|  Layer 3: COPY reqs.txt                   (Read-Only)             |
+-------------------------------------------------------------------+

|  Layer 2: WORKDIR /app                    (Read-Only)             |
+-------------------------------------------------------------------+

|  Layer 1: FROM python:3.11-slim           (Read-Only Base Image)  |
+-------------------------------------------------------------------+
                         ^
                         |  Immutable Image Layers (Bottom-Up Build)
```

#### Core Concepts

* **Image:** An immutable, read-only template composed of stacked filesystem layers plus runtime metadata (entrypoint, environment variables, exposed ports). Built deterministically from a `Dockerfile`.

* **Layer:** An incremental filesystem diff generated by a single `Dockerfile` instruction (`FROM`, `COPY`, `RUN`). Layers are content-addressable, cached locally, and shared across images—meaning unchanged steps are skipped on rebuilds.

* **Container:** A live (or stopped) runtime instance of an image. Docker mounts the read-only image layers together via a UnionFS (e.g., `overlay2`) and attaches a thin **read-write container layer** on top, along with isolated process namespaces and network interfaces.

#### LLMOps Caching & Optimization Takeaway

* **Order Instructions by Change Frequency:** Always copy `requirements.txt` and run `pip install` *before* copying `app/` source code. In AI stacks where `torch`, `transformers`, or `vllm` installations take gigabytes and several minutes, preserving layer cache on code edits cuts CI build times from minutes to seconds.

* **Copy-on-Write (CoW) & Ephemeral State:** Any file modified or written inside a running container lives only in the thin writable layer and is lost when the container terminates. Always externalize model weights, vector indices, and logs to mounted **Volumes** or object storage.


### Copy-on-Write (CoW) & Sidecar Containers

#### 1. Copy-on-Write (CoW): Purpose & Mechanics

**Why CoW is Required:**

* **Storage Deduplication:** Multiple containers running from the same heavy base image (e.g., an 8GB CUDA + PyTorch image) share the exact same underlying read-only image layers on disk instead of duplicating gigabytes per container.

* **Sub-Second Startup:** Docker does not copy the image filesystem when starting a container; it simply mounts the read-only layers and attaches an empty thin writable layer (`upperdir` in `overlay2`).

* **Image Immutability:** Guarantees that runtime mutations in one container never corrupt the underlying image or leak into sibling containers.

**What Happens When You Write or Modify a File:**
* **Creating a New File:** Written directly to the container's thin read-write layer (`upperdir`).
* **Modifying an Existing Image File (CoW Trigger):**
  1. The storage driver (`overlay2`) locates the file in the read-only lower layers (`lowerdir`).
  2. It copies the **entire file** up into the container's read-write layer (`upperdir`).
  3. Modifications are applied to the copied file in the writable layer, masking the original read-only version (`merged` view).

* **Deleting an Image File:** A "whiteout" file is created in the writable layer to hide the file from the container's view, while the actual bytes remain untouched in the read-only image layer.

> **LLMOps Production Warning:** Because CoW copies the *entire* file on even a 1-byte modification, modifying large files inside a container's writable layer (like SQLite vector databases, local model checkpoints, or massive log files) causes severe I/O latency and disk bloat. Always mount external **Volumes** or `tmpfs` for write-heavy paths.

---

#### 2. Sidecar Containers

**Definition:**
A secondary helper container deployed alongside the main application container within the **same Kubernetes Pod** (or Docker Compose network). Both containers share the exact same lifecycle, network namespace (`localhost`), and optionally mounted storage volumes.

**Why Use Sidecars (Separation of Concerns):**
* **Decoupled Infrastructure Logic:** Keeps the core LLM inference/agent code focused purely on business logic while offloading cross-cutting concerns (logging, security, routing, model fetching) to specialized containers.

* **Independent Updates & Reusability:** You can upgrade a telemetry collector or service mesh proxy without rebuilding or touching your heavy Python/CUDA application image.

**Common LLMOps Sidecar Patterns:**
* **Model Weight / LoRA Adapter Syncer:** A sidecar (or Init Container) continuously pulls updated LoRA weights or prompt configs from S3/GCS into a shared `emptyDir` volume so the inference engine (`vLLM` / `TGI`) hot-reloads them without downtime.

* **Observability & Telemetry Collectors:** OpenTelemetry Collector, Fluent Bit, or Prometheus exporters scraping LLM metrics (TTFT, token throughput, GPU utilization) and shipping traces/logs to Langfuse, Datadog, or Grafana.

* **Service Mesh & Auth Proxies:** Envoy (Istio) or OAuth2 proxies handling mTLS encryption, rate limiting, JWT validation, and retries over `localhost` before traffic hits the FastAPI/inference container.

### Layer Order and the Build Cache

Docker evaluates `Dockerfile` instructions sequentially from top to bottom. Once a layer's inputs (instruction string or copied file checksums) change, **that layer and every subsequent layer below it** have their caches invalidated and must be rebuilt.

#### Anti-Pattern vs. Cache-Optimized Pattern

##### Slow: Code Copied First (Cache Busting)
```dockerfile
FROM python:3.11-slim
WORKDIR /app

# Any edit to a single .py file invalidates this layer...
COPY . .

# ...forcing pip to re-download and reinstall every dependency on every build
RUN pip install -r requirements.txt

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
* **Impact:** Every prompt tweak, route change, or unit test edit busts the `COPY . .` checksum, triggering a full reinstallation of heavy AI packages (`torch`, `transformers`, `sentence-transformers`, `vllm`).

##### Fast: Dependencies Copied First (Cache Preserved)
```dockerfile
FROM python:3.11-slim
WORKDIR /app

# 1. Copy only the dependency manifest first
COPY requirements.txt .

# 2. Cached until requirements.txt actually changes
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy volatile application source code last
COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
* **Impact:** Code edits only invalidate the final `COPY app/ ./app/` layer. The heavy `pip install` layer is reused directly from cache, reducing CI rebuilds from minutes to seconds.

#### LLMOps Build Cache Best Practices

* **Order from Least Volatile to Most Volatile:** Place OS packages (`apt-get`), Python dependency manifests (`requirements.txt` / `pyproject.toml` + `uv.lock`), and static config files at the top; keep frequently edited application code and prompt templates at the bottom.

* **Use BuildKit Cache Mounts for Faster Dependency Installs:** When `requirements.txt` *does* change, avoid re-downloading multi-gigabyte wheels from PyPI by mounting a persistent BuildKit cache:
  ```dockerfile
  RUN --mount=type=cache,target=/root/.cache/pip \
      pip install -r requirements.txt
  ```

* **Pair with `.dockerignore`:** Exclude `.git/`, `.venv/`, `__pycache__/`, and local model weights so untracked workspace changes do not accidentally bust `COPY` layer checksums.

#### Scenario: CI/CD Pipelines (GitHub Actions, Jenkins, GitLab CI)

* **The Scenario:** You push a minor bug fix to a prompt template, RAG retriever logic, or FastAPI endpoint in `app/`, and your CI pipeline triggers `docker build` to create a new image for AWS EKS / KServe.
* **Why It Helps:** Because `requirements.txt` did not change, the CI runner (when configured with external layer caching such as `type=gha` or registry cache) skips downloading and installing multi-gigabyte AI libraries (`torch`, `transformers`, `vllm`, `sentence-transformers`).
* **Result:** Your CI build time drops from **5–10 minutes** down to **~5 seconds**.

### Core Dockerfile Instructions

| Instruction | What It Does | LLMOps Example |
| :--- | :--- | :--- |
| **`FROM`** | Sets the base image for subsequent layers (must be the first instruction, excluding `ARG`). | `FROM python:3.11-slim` |
| **`WORKDIR`** | Sets the active working directory inside the image (creates it if missing). | `WORKDIR /app` |
| **`COPY`** | Copies files/directories from the build context into the image filesystem. | `COPY requirements.txt .` |
| **`RUN`** | Executes shell commands at **build time** and commits the filesystem changes as a new layer. | `RUN pip install --no-cache-dir -r requirements.txt` |
| **`ENV`** | Sets persistent environment variables available during both build and container runtime. | `ENV PYTHONUNBUFFERED=1 PORT=8000` |
| **`EXPOSE`** | Documents the network port the application listens on (metadata only; does not publish ports). | `EXPOSE 8000` |
| **`CMD`** | Defines the default command or arguments executed at **runtime** (easily overridden via `docker run` or K8s `args`). | `CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]` |
| **`ENTRYPOINT`** | Configures the fixed container executable; any `CMD` values are appended to it as default flags. | `ENTRYPOINT ["python", "-m", "uvicorn"]` |

#### LLMOps Production Nuances

* **Always Use Exec Form (`["executable", "param"]`):** Write `CMD` and `ENTRYPOINT` as JSON arrays rather than shell strings (`CMD uvicorn ...`). Exec form runs the app directly as **PID 1** without wrapping it in `/bin/sh -c`, ensuring graceful `SIGTERM` signal handling during Kubernetes pod scale-downs.

* **Set `PYTHONUNBUFFERED=1`:** Standard in Python/LLM containers so `stdout`/`stderr` logs stream immediately to Docker/Kubernetes log collectors without getting stuck in Python's output buffer during crashes or OOM kills.

* **`ENTRYPOINT` + `CMD` Pattern:** Ideal for inference servers (e.g., `ENTRYPOINT ["vllm", "serve"]` with `CMD ["--model", "meta-llama/Llama-3.1-8B-Instruct"]`) so Kubernetes deployments can override model flags cleanly via `args` without rewriting the entrypoint binary.

### A Dockerfile for a FastAPI LLM App

#### Production-Ready Baseline `Dockerfile`

```dockerfile
# ==============================================================================
# STAGE 1: Builder (Installs dependencies into an isolated virtual environment)
# ==============================================================================
FROM python:3.11-slim AS builder

WORKDIR /build

# Create an isolated venv so all packages can be copied cleanly in one step
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:\$PATH"

# Copy requirements first to preserve Docker layer cache across code edits
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ==============================================================================
# STAGE 2: Production Runtime (Clean, minimal, and non-root)
# ==============================================================================
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:\$PATH" \
    PORT=8000

WORKDIR /code

# Create a dedicated non-root user for container security
RUN groupadd --system appgroup && \
    useradd --system --gid appgroup --create-home appuser

# Copy ONLY the pre-built virtual environment from Stage 1
COPY --from=builder /opt/venv /opt/venv

# Copy application code last and assign ownership to the non-root user
COPY --chown=appuser:appgroup app/ ./app/

# Switch from root to non-root user
USER appuser

EXPOSE 8000

# Verify FastAPI is alive using Python's built-in urllib (no curl needed)
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# Exec form (JSON array) runs Uvicorn as PID 1 for graceful SIGTERM shutdowns
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
---

* **Why `python:3.11-slim` over `:latest` or Alpine?**
  * Avoids `:latest` version drift. Uses Debian `glibc` instead of Alpine's `musl`, preventing broken C++ wheels in AI libraries (`numpy`, `pydantic`, `torch`, `faiss`).

* **Why Multi-Stage Build?**
  * Separates dependency installation from runtime. Keeps image size small and avoids shipping pip caches or build artifacts to production.

* **Why `requirements.txt` before `COPY app/`?**
  * Preserves layer caching. Code edits rebuild only the final `COPY` layer in ~1 second instead of reinstalling multi-gigabyte AI packages.

* **Why Non-Root `USER` (`appuser`)?**
  * Follows least-privilege security. Prevents container breakout/host root escalation if the API or LLM prompt pipeline is compromised.

* **Why `--host 0.0.0.0` & Exec Form `CMD`?**
  * `0.0.0.0` accepts external traffic from Docker/Kubernetes Services (unlike `127.0.0.1`). 
  * JSON array `CMD` runs Uvicorn directly as PID 1 so Kubernetes `SIGTERM` signals trigger graceful shutdowns.

#### Bonus Interview Follow-Ups (Keep It Brief)

* **If asked about faster builds (`uv`):** *"In newer repos using `pyproject.toml`, I swap `pip` for `uv sync --frozen` in the builder stage for 10x faster deterministic lockfile installs."*

* **If asked about Distroless:** *"For pure API/agent routers with strict CVE compliance, I switch Stage 2 to `gcr.io/distroless/cc-debian12:nonroot` to strip out `bash` and `apt`—though for heavy local ML/CUDA workloads, `slim` or NVIDIA base images are safer due to shared C++ system libraries."*

---

#### Key Design Decisions & Why They Matter

1. **Pin the Base Image (`python:3.11-slim`):**
   * Avoids `:latest` tags that drift silently and break dependencies. The `-slim` variant strips unnecessary OS tools—cutting base image size from ~1GB down to ~130MB and shrinking the security attack surface.

2. **Multi-Stage Build (`builder` → `runtime`):**
   * Compiles heavy Python/AI wheels inside Stage 1 using `build-essential`, then copies only `/opt/venv` into Stage 2. C compilers and build caches never ship to production.

3. **Dependencies Before Code (`COPY requirements.txt` → `pip install` → `COPY app/`):**
   * Preserves Docker's sequential layer cache. Heavy LLM libraries (`torch`, `transformers`, `langchain`, `sentence-transformers`) stay cached across code edits, cutting CI rebuilds from minutes to seconds.

4. **Disable Pip Cache (`--no-cache-dir`):**
   * Stops `pip` from storing multi-gigabyte `.whl` archives in `/root/.cache/pip` inside the image layer.

5. **Non-Root `USER` (`appuser`) + `--chown`:**
   * Containers run as `root` by default. Switching to a dedicated non-root user prevents privilege escalation if the API or LLM prompt pipeline is ever compromised.

6. **Built-In `HEALTHCHECK`:**
   * Uses Python's standard library (`urllib.request`) to verify `/health` responds with HTTP 200—without needing to install `curl` or `wget`. (`--start-period=15s` gives embedding models or clients time to warm up before failures count.)

7. **Bind to All Interfaces (`--host 0.0.0.0`) & Exec Form `CMD`:**
   * `uvicorn` defaults to `127.0.0.1` (reachable only inside the container). Binding to `0.0.0.0` allows external traffic from Docker port mappings and Kubernetes Services, while JSON array `CMD` ensures graceful `SIGTERM` shutdowns as PID 1.

### Dockerfile Best Practices (LLMOps & Production Reference)

#### 1. Pin Versions
* **Rule:** Always specify an explicit base image tag (e.g., `python:3.11.9-slim`, never `:latest`) and pin exact package versions in `requirements.txt` or `uv.lock`.
* **Why It Matters:** Prevents silent upstream OS or library updates (`torch`, `pydantic`, `transformers`, `openai`) from breaking builds or altering inference behavior between dev and production.

#### 2. Order Instructions for the Build Cache
* **Rule:** Arrange instructions from least volatile to most volatile: base image → OS packages → dependency manifest → `pip install` → application code (`COPY app/`).
* **Why It Matters:** Docker invalidates all subsequent layers once a layer changes. Isolating heavy AI dependency layers keeps CI rebuilds under a few seconds on routine code or prompt updates.

#### 3. Use `.dockerignore`
* **Rule:** Exclude `.git/`, `.venv/`, `__pycache__/`, `.env`, local datasets, and cached model weights from the build context.
* **Why It Matters:** Shrinks the build context sent to the Docker daemon, prevents local environment files or secrets from accidentally leaking into image layers, and stops untracked workspace files from busting `COPY` caches.

#### 4. One Process Per Container
* **Rule:** Run a single primary concern per container—keep the FastAPI/inference server in its own container, and run vector databases (`pgvector`, `Qdrant`), Redis caches, or observability collectors in separate containers.
* **Why It Matters:** Enables independent horizontal scaling (e.g., scaling GPU inference pods separately from database pods), clean lifecycle management, and proper `SIGTERM` signal handling as PID 1.

#### 5. Never Bake Secrets into Images
* **Rule:** Never hardcode API keys (`OPENAI_API_KEY`, `HF_TOKEN`, DB credentials) in `ENV`, `ARG`, or copied `.env` files. Inject them at runtime via Kubernetes Secrets, AWS Secrets Manager, or `docker run --env-file`.
* **Why It Matters:** Image layers are immutable and inspectable (`docker history`). Even if you delete a secret in a later `RUN` layer, it remains recoverable in the underlying layer history.

#### 6. Keep Images Small & Scanned
* **Rule:** Use `-slim` base images, `--no-cache-dir`, and multi-stage builds to strip build tools (`gcc`), and integrate vulnerability scanning (`Trivy`, `Grype`, AWS ECR scanning) into CI.
* **Why It Matters:** Smaller images pull faster onto Kubernetes worker nodes during autoscaling events (reducing cold-start latency) and minimize the CVE attack surface in production.

[CVE](https://www.redhat.com/en/topics/security/what-is-cve)

>CVE, short for Common Vulnerabilities and Exposures, is a list of publicly disclosed computer security flaws. When someone refers to a CVE, they mean a security flaw that's been assigned a CVE ID number.

>Security advisories issued by vendors and researchers almost always mention at least 1 CVE ID. CVEs help IT professionals coordinate their efforts to prioritize and address these vulnerabilities to make computer systems as secure as possible.

> A vulnerability is a defect or bug in code (e.g., buffer overflow, SQL injection) that an attacker directly exploits to bypass security controls or run unauthorized commands.

>An exposure is an insecure system configuration or state (e.g., default passwords, exposed management ports, sensitive info leakage) that gives attackers unauthorized access or intelligence, even without a software bug.

### Container Registries and Tagging Strategy

Container registries (such as Docker Hub, [GitHub Container Registry (GHCR)](https://github.com "GitHub Container Registry and Actions"), AWS ECR, and GCP Artifact Registry) store, version, and distribute immutable OCI images across CI/CD pipelines and Kubernetes clusters.

#### Anatomy of an Image Reference

```text
ghcr.io / your-user / llmops-rag : 0.1.0-a1b2c3d
└──┬──┘   └────┬────┘   └────┬─────┘   └──────┬──────┘
Registry   Namespace     Repository          Tag
```

* **Registry (`ghcr.io`):** The host server storing the artifacts (defaults to `docker.io` if omitted).
* **Namespace (`your-user`):** The user account, GitHub organization, or AWS account/project owning the image.
* **Repository (`llmops-rag`):** The specific service or model-serving application name.
* **Tag (`0.1.0-a1b2c3d`):** A human-readable pointer to a specific image build.

---

#### Production Tagging Rules

1. **Use Semantic Versioning (`0.1.0`):**
   * Tag releases using SemVer (`MAJOR.MINOR.PATCH`) so teams immediately know whether a release introduces breaking API/prompt schema changes, new features, or patches.
2. **Append the Git Commit SHA (`0.1.0-a1b2c3d`):**
   * Combine the release version with the short Git commit SHA. This gives instant traceability from a running Kubernetes pod back to the exact source code, prompt template, and `requirements.txt` commit that built it.
3. **Never Use `:latest` in Production:**
   * `:latest` is just a mutable pointer that gets overwritten on every push. Deploying `:latest` breaks reproducibility, makes rollbacks unreliable, and causes Kubernetes nodes to run mismatched versions depending on when each node pulled the image.
4. **Pin by Digest (`@sha256:...`) for Strict Immutability:**
   * Tags can technically be overwritten, whereas a cryptographic SHA-256 digest (`ghcr.io/your-user/llmops-rag@sha256:9f86d0...`) permanently identifies one exact byte-for-byte image forever. Production Helm charts and GitOps tools (like ArgoCD) use digests when strict auditability and zero-drift guarantees are required.

### Essential Docker Commands (LLMOps Daily Reference)

#### Build, Run & Lifecycle Management

| Command | What It Does |
| :--- | :--- |
| `docker build -t llmops-rag:0.1.0 .` | Builds an image from the `Dockerfile` in the current directory (`.`) and tags it. |
| `docker run -d -p 8000:8000 --name api llmops-rag:0.1.0` | Starts a container in detached mode (`-d`) and maps host port `8000` to container port `8000`. |
| `docker run -d --env-file .env -p 8000:8000 --name api llmops-rag:0.1.0` | Passes runtime API keys (`OPENAI_API_KEY`, `HF_TOKEN`) from a local `.env` file without baking them into the image. |
| `docker run -d --gpus all -p 8000:8000 vllm/vllm-openai:latest` | Exposes host NVIDIA GPUs to the container via the NVIDIA Container Toolkit for local LLM inference. |
| `docker run -d -v $(pwd)/app:/code/app -p 8000:8000 llmops-rag:0.1.0` | Mounts local source code into the container for live hot-reload development without rebuilding. |
| `docker ps -a` *(or `docker container ls -a`)* | Lists all running containers (plus stopped/crashed containers with `-a`). |
| `docker stop api && docker rm api` | Sends `SIGTERM` for graceful shutdown, then removes the stopped container (`docker rm -f api` does both forcefully). |
| `docker image rm llmops-rag:0.1.0` *(or `docker rmi`)* | Deletes a local image to free up disk space. |

#### Debugging, Inspection & Cleanup

| Command | What It Does |
| :--- | :--- |
| `docker logs -f --tail 100 api` | Streams live `stdout`/`stderr` logs (`-f`) starting from the last 100 lines. |
| `docker exec -it api sh` *(or `bash`)* | Opens an interactive shell inside a running container to inspect files, env vars, or network connectivity. |
| `docker inspect api` | Dumps full JSON metadata (IP address, mounted volumes, environment variables, healthcheck status, exit codes). |
| `docker stats` | Displays a live stream of CPU, RAM, and network I/O usage per container (essential for catching Python/embedding OOMs). |
| `docker history llmops-rag:0.1.0` | Shows every image layer and its exact size in MB/GB—used to spot which `RUN` or `COPY` step bloated your image. |
| `docker system prune -af` | Purges all stopped containers, dangling build caches, and unused images to reclaim gigabytes of disk space. |

### The Container Lifecycle

#### Lifecycle State Diagram

```text
+---------------+    docker create    +---------------+    docker start     +---------------+

|               | ------------------> |               | ------------------> |               |
|     Image     |                     |    Created    |                     |    Running    |
|  (Read-Only)  | ------------------> |  (Filesystem  |                     |  (PID 1 Live) |
+---------------+     docker run      |   Allocated)  | <------------------ +---------------+
                    (create + start)  +---------------+     docker stop             |

                                              |            (SIGTERM -> SIGKILL)     |
                                              |                                     |
                                              | docker rm                           | Process Exits
                                              v                                     v
                                      +---------------+                     +---------------+

                                      |    Removed    | <------------------ |    Stopped    |
                                      | (Writable     |      docker rm      | (Exit Code    |
                                      |  Layer Gone)  |                     |  Recorded)    |
                                      +---------------+                     +---------------+
```

#### Core Lifecycle Principles for LLMOps

* **Data Is Temporary (Ephemeral Writable Layer):**
  * Any files written inside a container's writable layer (logs, SQLite vector indices, downloaded Hugging Face model caches) vanish permanently when `docker rm` executes.
  * **Rule:** Always externalize persistent state to **Docker Volumes**, bind mounts, or cloud object storage (S3/GCS).

* **Containers Are Disposable (Immutable Infrastructure):**
  * Treat containers like cattle, not pets. Never SSH/exec into a running container to patch code or install packages manually—those changes disappear on restart and cause configuration drift.
  * **Rule:** Fix the `Dockerfile` or code, rebuild a new image, and replace the running container.

* **Exit Codes Tell a Story:**
  * When a container stops, inspect its exit status via `docker ps -a` and `docker logs <name>` to diagnose why PID 1 terminated:
    * **`Exit Code 0`:** Clean, intentional finish (e.g., an ingestion batch job completed).
    * **`Exit Code 1`:** Application error or unhandled Python exception (`ImportError`, missing API key, syntax error).
    * **`Exit Code 137` (`128 + 9` = `SIGKILL`):** Out-of-Memory (**OOMKilled**) by the Linux kernel—very common when loading large embedding models or unbatched documents without enough container RAM—or force-killed after failing to handle `SIGTERM` within the grace period.
    * **`Exit Code 143` (`128 + 15` = `SIGTERM`):** Graceful termination requested by Docker or Kubernetes during a rollout or scale-down.

### Running and Debugging Containers

#### Common Failure Symptoms & Fixes

| Symptom | Likely Cause | First Check or Fix |
| :--- | :--- | :--- |
| **Exits immediately** (`Exited (1)`) | Startup crash, syntax error, or wrong `CMD`/`ENTRYPOINT` path | Run `docker logs <name>` to inspect the Python traceback or entrypoint error. |
| **Port not reachable** (`Connection refused` / reset) | Missing `-p` port mapping, or server bound to `127.0.0.1` instead of `0.0.0.0` | Publish port via `-p 8000:8000` and bind server to `--host 0.0.0.0`. |
| **`ModuleNotFoundError`** | Package missing from `requirements.txt`, wrong Python/venv `PATH`, or `.dockerignore` excluded local modules | Verify `requirements.txt`, check `which python` inside the container, and rebuild (`docker build`). |
| **API key / config not found** | Secrets/env vars were not injected at container runtime | Pass `--env-file .env` or `-e OPENAI_API_KEY=...` on `docker run`. |
| **Code changes not visible** | Container is still running from the older cached image tag | Rebuild image (`docker build -t ...`), stop/remove the old container (`docker rm -f <name>`), and start a new one. |
| **Container killed silently** (`Exited (137)`) | Out-of-Memory (**OOMKilled**) while loading embedding models or large PDFs | Check `docker inspect <name>` (`"OOMKilled": true`) and increase memory limit (`--memory`). |
| **Need to inspect live state** | Need to verify file paths, mounted volumes, env vars, or network DNS | Open an interactive shell with `docker exec -it <name> sh` *(or `bash`)*. |

#### Essential Diagnostic Commands

* **`docker logs -f --tail 100 <name>`:** Streams live `stdout`/`stderr` output (requires `PYTHONUNBUFFERED=1` so Python logs flush immediately without buffering).
* **`docker inspect <name>`:** Outputs complete low-level JSON state—including exact `ExitCode`, `OOMKilled` flag, IP address, mounted volume paths, and active `ENV` variables.
* **`docker stats`:** Real-time dashboard of container CPU, RAM usage vs. limit, and network I/O—critical for catching memory leaks or embedding spikes before OOM crashes occur.
* **`docker run --rm -it <image> sh`:** Overrides `CMD` to boot a failing image straight into an interactive shell when a crash happens too fast for `docker exec` to attach.

### Containerizing LLM Apps: What Is Different

Standard stateless microservices are small and self-contained. LLM and RAG applications introduce unique constraints around credentials, multi-gigabyte artifacts, network bindings, and cold-start readiness:

#### 1. Keep Keys & Secrets Outside the Image
* **Rule:** Never `COPY .env` or hardcode provider credentials (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `HF_TOKEN`, vector DB secrets) inside the `Dockerfile`. Inject them at runtime via `--env-file .env`, `-e`, or Kubernetes Secrets.
* **Why It Matters:** Image layers are immutable and inspectable via `docker history`. Baking keys into an image leaks credentials to anyone with registry pull access and forces an image rebuild every time you rotate an API key.

#### 2. Keep Big Files Out (Model Weights & Datasets)
* **Rule:** Do not bake multi-gigabyte model weights (`.safetensors`, `.gguf`), embedding checkpoints, or raw document corpora into image layers. Exclude them via `.dockerignore` and mount them at runtime using **Docker Volumes**, Kubernetes Persistent Volumes (PVCs), or dynamic downloads from Hugging Face / S3.
* **Why It Matters:** Baking 10GB+ weights into an image creates sluggish CI builds, slow registry pushes, and painful cold-start delays when Kubernetes autoscaler pulls the image onto new worker nodes.

#### 3. Bind to `0.0.0.0` and Publish Ports
* **Rule:** Configure your inference or API server (`uvicorn`, `vllm`, `gradio`) to listen on `0.0.0.0` rather than `127.0.0.1`, document the port with `EXPOSE`, and explicitly publish it at runtime (`-p 8000:8000`).
* **Why It Matters:** Binding to `127.0.0.1` restricts traffic strictly to processes *inside* the container's loopback interface—making the service unreachable from the host machine, sibling containers in Docker Compose, or Kubernetes Services.

#### 4. Add a Lightweight `/health` Endpoint
* **Rule:** Implement a dedicated `GET /health` route in FastAPI that returns HTTP `200 OK` without invoking an expensive LLM call (and wire it to Docker's `HEALTHCHECK` and Kubernetes `livenessProbe` / `readinessProbe`).
* **Why It Matters:** LLM apps often take several seconds to initialize embedding models, tokenizer caches, or vector DB connection pools. A `/health` endpoint ensures orchestrators do not route live user traffic to the container before it is actually ready to serve.

### Module Overview & Core Pillars

Productionizing LLM and RAG containers requires moving beyond basic builds to minimize image footprint, persist stateful data outside ephemeral layers, enforce least-privilege security, and catch vulnerabilities before deployment:

| Pillar | Mechanism | LLMOps Production Impact |
| :--- | :--- | :--- |
| **Smaller** | **Multi-stage builds** | Strips build compilers (`gcc`), package caches, and dev tools—reducing image size and accelerating Kubernetes node pulls during autoscaling. |
| **Persistent** | **Volumes & Networks** | Decouples Hugging Face model weights, local vector indices, and logs from the container's ephemeral writable layer while isolating service-to-service traffic. |
| **Secret-Safe** | **Runtime secrets & BuildKit mounts** | Keeps API keys (`OPENAI_API_KEY`, `HF_TOKEN`) and private registry credentials out of immutable image layers and `docker history`. |
| **Hardened** | **Non-root `USER` & minimal capabilities** | Enforces least privilege (`UID != 0`), read-only root filesystems, and dropped Linux capabilities to contain blast radius from prompt-injection or API exploits. |
| **Scanned** | **Trivy vulnerability scanning** | Audits OS packages and Python dependencies (`requirements.txt` / `uv.lock`) for High/Critical CVEs in CI before pushing images to GHCR or AWS ECR. |

### From "Works Locally" to Production-Ready

#### Baseline vs. Production Gaps

A container that builds, maps port `8000`, and responds locally is only a development prototype. Shipping a baseline `Dockerfile` directly to production introduces four critical risks:

| Gap | What Happens in a Naive Build | Production Risk |
| :--- | :--- | :--- |
| **Too Big** | Compilers (`gcc`), package headers, and `pip` caches ship inside the final image. | Bloated multi-GB artifacts slow down CI/CD pushes, node pulls, and pod autoscaling. |
| **Runs as `root`** | Default container user is `UID 0` (`root`). | Any RCE vulnerability in your API, dependency, or agent tool execution grants full root control inside the container. |
| **No Health Signal** | Process PID 1 is alive, so Docker/K8s assumes the app is healthy. | A deadlocked event loop or stuck model loader continues receiving live user traffic instead of triggering an automated restart. |
| **Unknown CVEs** | Base OS packages and Python wheels (`torch`, `cryptography`, `urllib3`) are never audited. | Known critical vulnerabilities deploy silently into production environments. |

---

#### Why Image Size Matters for LLM Apps

1. **Pull Time (Deployment Velocity):**
   * Every ephemeral CI runner and new Kubernetes worker node must pull uncached image layers from the registry (ECR/GHCR). Multi-gigabyte images turn routine deployments into multi-minute bottlenecks.
2. **Start & Scale-Out Latency (HPA / KEDA):**
   * Horizontal pod autoscaling under traffic spikes is gated by `ImagePull` time. Smaller images drastically reduce cold-start latency when spinning up new inference or RAG API replicas.
3. **Reduced Attack Surface:**
   * Every OS binary (`curl`, `gcc`, `apt`, `perl`) shipped in the runtime image is another potential source of CVEs. Removing unused packages directly reduces security audit findings.
4. **Storage & Egress Bandwidth Costs:**
   * Cloud registries (AWS ECR, GCP Artifact Registry) and cross-AZ data transfers bill per gigabyte stored and pulled—multiplied across dozens of tagged releases in CI/CD.

##### Base Image Footprint Reference (`docker images`)

| Base Image Variant | Approximate Size | Typical LLMOps Use Case |
| :--- | :--- | :--- |
| **`python:3.11` (Full Debian)** | ~1.0 GB | Local debugging only (contains full compilers, dev headers, and OS tools). |
| **`python:3.11-slim`** | ~150 MB | Standard production base for FastAPI RAG orchestrators, agents, and API gateways. |
| **`nvidia/cuda:12.x-runtime`** | 3 GB – 8+ GB | GPU-accelerated inference servers (`vLLM`, `TGI`) and local embedding/reranker pods. |

### Choosing a Base Image (LLMOps Selection Matrix)

Selecting the right `FROM` image balances image footprint, C++ wheel compatibility (`numpy`, `torch`, `faiss`, `pydantic`), GPU support, and security posture:

| Base Image | Relative Size | Best For | Watch Out For (LLMOps Caveats) |
| :--- | :--- | :--- | :--- |
| **`python:3.11`** *(Full Debian)* | Large (~1.0 GB) | Quick local experiments & heavy source compilation | Ships unnecessary compilers (`gcc`), dev headers, and OS utilities that bloat pulls and expand CVE exposure. |
| **`python:3.11-slim`** *(Debian Slim)* | Small (~150 MB) | **Default production choice** for FastAPI RAG apps & agent orchestrators | Strips C compilers—pair with a multi-stage builder if a dependency needs `build-essential` to compile wheels. |
| **`python:3.11-alpine`** | Smallest (~50 MB) | Static Go/Rust binaries, lightweight proxies | Uses `musl libc` instead of Debian `glibc`—breaks pre-compiled PyPI wheels (`torch`, `numpy`, `onnxruntime`), forcing slow C++ builds from source. |
| **`gcr.io/distroless/python3-debian12`** | Small (~50 MB) | Hardened production runtime stages with strict CVE compliance | Contains **no shell (`/bin/sh`)** or package manager (`apt`), making live debugging (`kubectl exec`) harder and requiring ephemeral debug containers. |
| **`nvidia/cuda:12.x-runtime-ubuntu22.04`** | Multi-GB (3–8+ GB) | GPU-accelerated model serving (`vLLM`, `TGI`, local embeddings) | Always choose **`-runtime`** over **`-devel`** for production (`-devel` includes full `nvcc` CUDA compilers and headers, adding several extra gigabytes). |

#### Base Image Tagging Best Practice
* **Pin Exact Versions & OS Releases:** Even `-slim` tags shift over time (e.g., Debian Bookworm vs. Trixie or minor Python security bumps). Pin both the Python patch version and Debian release—such as `python:3.11.11-slim-bookworm`—or pin by SHA-256 digest (`@sha256:...`) so builds stay 100% deterministic across CI and production.

### Layer Hygiene: Three Essential Habits

Because every `RUN` and `COPY` instruction creates an immutable filesystem layer, keeping images lean and builds fast comes down to three disciplined habits:

#### 1. Order Instructions for the Build Cache
* **Rule:** Copy `requirements.txt` and install Python dependencies *before* copying application source code (`COPY app/ ./app/`).
* **Code:**
  ```dockerfile
  COPY requirements.txt .
  RUN pip install --no-cache-dir -r requirements.txt
  COPY app/ ./app/
  ```
* **Why It Matters:** Docker invalidates subsequent layers whenever an earlier layer changes. Separating dependency installation from volatile application code ensures heavy AI packages (`torch`, `transformers`, `sentence-transformers`) remain cached across code commits.

#### 2. Do Not Keep `pip`'s Download Cache
* **Rule:** Always pass `--no-cache-dir` when installing Python packages inside a `Dockerfile` (unless using a BuildKit `--mount=type=cache`).
* **Code:**
  ```dockerfile
  RUN pip install --no-cache-dir -r requirements.txt
  ```
* **Why It Matters:** By default, `pip` saves downloaded `.whl` archives in `/root/.cache/pip` inside that image layer—adding hundreds of megabytes or gigabytes of dead weight to your final image.

#### 3. Clean Up Temporary Files in the *Same* `RUN` Layer
* **Rule:** Chain package installation and cleanup (`rm -rf /var/lib/apt/lists/*`) within a single `RUN` instruction using `&&`.
* **Code:**
  ```dockerfile
  RUN apt-get update && apt-get install -y --no-install-recommends \
      curl \
      && rm -rf /var/lib/apt/lists/*
  ```
* **Why It Matters:** Docker layers are append-only. If you download `apt` metadata in Layer 3 and run `rm -rf /var/lib/apt/lists/*` in Layer 4, Docker only marks the files as hidden (whiteout) in Layer 4—the original bytes remain permanently stored in Layer 3 and still ship inside the image.

### Keep the Build Context Clean: `.dockerignore`

#### Why `.dockerignore` Matters

* **Faster Build Transfers:** Before building an image, the Docker CLI sends the entire directory (the build context) to the Docker daemon. Excluding large folders like `.venv` or local datasets speeds up this transfer significantly.
* **Prevents Secret Leaks:** Excluding `.env` files and local credentials stops sensitive API keys from accidentally entering image layers if someone runs `COPY . .`.
* **Protects the Build Cache:** Changes to ignored files (such as `README.md` or unit tests) will no longer invalidate your `COPY` layer cache during rebuilds.
* **Works Like `.gitignore`:** It uses the exact same pattern-matching syntax as `.gitignore`, but controls what Docker sees during `docker build`.

#### Recommended `.dockerignore` Template

```text
.git
.gitignore
.venv
__pycache__/
*.pyc
.env
.env.*
tests/
terraform/
k8s/
*.md
Dockerfile
.dockerignore
```

#### Golden Rule
Never allow `.env` files or private keys to enter the build context, and explicitly copy only the specific folders your application needs at runtime (`COPY app/ ./app/`) rather than using `COPY . .`.

### Multi-Stage Builds: Build, Then Ship

A multi-stage build uses two `FROM` instructions inside a single `Dockerfile`. It separates heavy dependency compilation from the clean runtime environment so build tools never reach production.

#### Multi-Stage Build Flow Diagram

```text
+-----------------------------------+          +-----------------------------------+

|         STAGE 1: builder          |          |         STAGE 2: runtime          |
|      (Temporary Workspace)        |          |     (Final Production Image)      |
+-----------------------------------+          +-----------------------------------+

| - Base image with pip & compilers |          | - Fresh python:3.11-slim image    |
| - Create /opt/venv virtualenv     |          | - Copy ONLY /opt/venv             |
| - Install all Python dependencies | -------> | - Copy app/ source code           |
| - C/C++ build tools allowed here  |  COPY    | - Non-root user & HEALTHCHECK     |
+-----------------------------------+  --from  +-----------------------------------+

                 |                                               |
                 v                                               v
    [ Discarded after build ]                       [ Pushed to Registry & Shipped ]
```

#### How Each Stage Works

* **Stage 1 (`builder`):**
  * Starts from a base image containing `pip` and any necessary C/C++ compilers (`build-essential`, `build tools`).
  * Creates an isolated virtual environment (`/opt/venv`) and installs all Python dependencies into it.
  * Once the build finishes, this entire stage—along with its compilers, caches, and intermediate files—is thrown away.
* **Stage 2 (`runtime`):**
  * Starts from a brand-new, clean `python:3.11-slim` base image.
  * Uses `COPY --from=builder /opt/venv /opt/venv` to pull over only the finished virtual environment.
  * Copies the application source code, configures a non-root user and `HEALTHCHECK`, and produces the final lightweight image you push to your registry.

### The Production `Dockerfile`

#### Complete Multi-Stage `Dockerfile`

```dockerfile
# ==============================================================================
# STAGE 1: Builder (Installs dependencies into an isolated prefix directory)
# ==============================================================================
FROM python:3.11-slim AS builder

RUN pip install --no-cache-dir --upgrade pip

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ==============================================================================
# STAGE 2: Runtime (Clean slim image, non-root user, and built-in healthcheck)
# ==============================================================================
FROM python:3.11-slim AS runtime

ENV PYTHONUNBUFFERED=1

# Create a dedicated non-root system user
RUN useradd --system app

WORKDIR /app

# Copy ONLY the installed Python packages from Stage 1 into /usr/local
COPY --from=builder /install /usr/local

# Copy application code and static assets owned by the non-root user
COPY --chown=app:app main.py .
COPY --chown=app:app docs/ ./docs/

# Drop root privileges for all subsequent instructions and runtime
USER app

EXPOSE 8000

# Built-in health check using Python's standard library (no curl needed)
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

#### Key Parts Explained

* **`AS builder`:** Names the first stage so Stage 2 can reference and copy files directly from it while discarding everything else.
* **`--prefix=/install` (or `/opt/venv`):** Installs all Python packages and CLI binaries (`uvicorn`) into one clean directory instead of scattering them across system folders.
* **`COPY --from=builder /install /usr/local`:** Carries only the finished packages into Stage 2—leaving `pip` upgrade caches and any build artifacts behind.
* **`USER app` + `--chown=app:app`:** Ensures the application runs without `root` privileges and owns its working files cleanly.
* **`HEALTHCHECK`:** Uses Python's built-in `urllib.request` with a 2-second timeout to verify `/health` responds, avoiding the need to install `curl` in the slim image.

### Measure It: Before and After Optimization

Optimization without measurement is guesswork. Always verify how much footprint you removed between single-stage and multi-stage builds—and prove that no build caches or compilers leaked into the final layers.

#### Inspection & Measurement Commands

```bash
# Build the optimized multi-stage image
docker build -t llmops-rag:0.2.0 .

# Compare image tags and total human-readable sizes side by side
docker images llmops-rag

# Inspect the exact size added by every single Dockerfile layer
docker history llmops-rag:0.2.0

# Extract the exact raw byte size (useful for CI/CD size-gate checks)
docker image inspect llmops-rag:0.2.0 --format '{{.Size}}'
```

#### Useful Analysis Tools

* **`docker history <image>`:** Lists every layer from top to bottom along with its exact size, immediately revealing if an `apt-get` or `pip` cache bloated a layer.
* **`dive <image>` *(optional CLI tool)*:** Interactive terminal UI that lets you inspect the filesystem diff of each layer and spot wasted space or duplicated files.
* **`docker system df`:** Summarizes total host disk usage across images, containers, local volumes, and build cache.

### Data That Survives: Volumes and Mounts

Because a container's writable layer is destroyed when the container is removed, stateful LLMOps workloads require explicit storage mounts:

#### Storage Options Comparison

| Mount Type | Where Data Lives | Best Use Case in LLMOps | CLI Flag Example |
| :--- | :--- | :--- | :--- |
| **Named Volume** | Managed by Docker on the host filesystem (`/var/lib/docker/volumes/`) | Persistent vector databases (`Qdrant`, `pgvector`, `Chroma`), Hugging Face model caches, and SQLite state | `-v qdrant_data:/qdrant/storage` |
| **Bind Mount** | Any explicit path on the host machine | Live source code hot-reloading and read-only (`:ro`) config files during local development | `-v ./config:/app/config:ro` |
| **`tmpfs` Mount** | Host RAM only (never written to disk; wiped on container stop) | Scratch files, temporary audio/PDF parsing chunks, or decrypted secrets | `--tmpfs /tmp` |
| **Container Layer** *(Default)* | Ephemeral Copy-on-Write layer tied to one container | Short-lived runtime temp files you never need to keep | *(None — default behavior)* |

#### LLMOps Storage Best Practices

* **Golden Rule:** *If losing the data on a container restart or upgrade would hurt, put it in a **Volume**.*
* **Cache Hugging Face / Embedding Models in Volumes:** Mount `/root/.cache/huggingface` (or `/home/app/.cache/huggingface`) to a named volume (`-v hf_cache:/home/app/.cache/huggingface`) so restarting or rebuilding your inference container doesn't re-download gigabytes of model weights.
* **Use `:ro` (Read-Only) for Config Bind Mounts:** Appending `:ro` (e.g., `-v ./prompts:/app/prompts:ro`) prevents a compromised container from modifying host configuration files.

### Where We Need Volumes in LLMOps

In production AI stacks, stateless compute containers (APIs and inference workers) should remain disposable while stateful artifacts live in persistent **Docker Volumes**:

#### Key LLMOps Volume Use Cases

1. **Vector Database Storage (`Qdrant` / `pgvector` / `Chroma`):**
   * Stores vector embeddings, HNSW indices, and metadata payloads outside the container so ingested knowledge bases survive container restarts, crashes, and version upgrades.
2. **Model & Embedding Cache (`Hugging Face`):**
   * Local embedding models, rerankers, and LLM weights (`.safetensors`, `.gguf`) span gigabytes. Mounting `/home/app/.cache/huggingface` (or `/root/.cache/huggingface`) to a volume ensures models are downloaded once and reused across container rebuilds.
3. **Compliance & Audit Logs:**
   * Persists structured JSON request/response logs, prompt traces, and guardrail audit trails outside the ephemeral container lifecycle for debugging and compliance reviews.

#### Hands-On Volume Lifecycle Commands

```bash
# 1. Create an explicit named volume managed by Docker
docker volume create qdrant_data

# 2. Run Qdrant with its storage directory mounted to the persistent volume
docker run -d \
  --name qdrant \
  -p 6333:6333 \
  -v qdrant_data:/qdrant/storage \
  qdrant/qdrant:v1.12.4

# 3. Force-remove the container — the container vanishes, but the volume persists
docker rm -f qdrant

# 4. Verify the volume and all indexed vectors remain intact on the host
docker volume ls
```

> **Pro Tip:** When running containers as a non-root `USER` (e.g., `app`), pre-create the volume or ensure the target mount directory inside the image is owned by `app:app`, otherwise Docker initializes an empty volume owned by `root` and causes `PermissionError` when your app tries to write cache files or logs.

### Container Networking: Talk by Name

Containers connected to a **user-defined bridge network** automatically discover and communicate with each other using their container names as hostnames via Docker's embedded DNS server (`127.0.0.11`).

#### Bridge Network Topology Diagram

```text
Host Machine (Port 8000 exposed via -p 8000:8000)
  |
  v
+-------------------------------------------------------------------+

|               User-Defined Bridge Network: llmnet                 |
|                  (Built-in Docker DNS Resolution)                 |
|                                                                   |
|  +-----------------------+    http://qdrant:6333    +-----------+ |
|  |         app           | -----------------------> |  qdrant   | |
|  |   FastAPI (:8000)     |    (Internal DNS)        |  (:6333)  | |
|  +-----------------------+                          +-----------+ |
|                                                      (No -p port  |
|                                                      needed on    |
|                                                      host!)       |
+-------------------------------------------------------------------+
```

#### Hands-On Bridge Network Setup

```bash
# 1. Create an isolated user-defined bridge network
docker network create llmnet

# 2. Start Qdrant attached to llmnet (note: no -p flag needed for internal-only DBs!)
docker run -d \
  --network llmnet \
  --name qdrant \
  -v qdrant_data:/qdrant/storage \
  qdrant/qdrant:v1.12.4

# 3. Start the FastAPI RAG app on the same network and reference Qdrant by name
docker run -d \
  --network llmnet \
  --name api \
  -e QDRANT_URL=http://qdrant:6333 \
  -p 8000:8000 \
  llmops-rag:0.2.0
```

#### Key Networking Rules & Gotchas

* **The `localhost` Trap:** Inside a container, `localhost` (`127.0.0.1`) always refers to **that specific container's own loopback interface**—never your host laptop and never a sibling container. Always use the target container's name (e.g., `http://qdrant:6333`).
* **Keep Internal Services Off the Host Network:** Because `app` and `qdrant` share `llmnet`, Qdrant does not need `-p 6333:6333` published to the host machine—reducing external network exposure while allowing `app` to reach port `6333` internally.
* **User-Defined Bridge vs. Default `bridge`:** Always create a custom network (`docker network create llmnet`). Docker's legacy default `bridge` network does **not** support automatic container-name DNS resolution.

### Publishing ports without over-exposing

| Flag | Meaning | Exposure |
| :--- | :--- | :--- |
| `-p 8000:8000` | Host port 8000 to container port 8000 | All network interfaces |
| `-p 127.0.0.1:8000:8000` | Same, bound to loopback | This machine only |
| `-p 8080:8000` | Different host port, same container port | All network interfaces |
| `(no -p)` | Reachable only by containers on the same network | Not published |

Two sides, two bind addresses. The app inside the container must listen on `0.0.0.0` to be reachable. The published port on the host should be `127.0.0.1` unless you mean to share it.


### Docker Configuration: ARG, ENV and Runtime Variables

Docker supports different ways to configure variables depending on when they are needed.

| Mechanism | When it exists | Visible in image? | Use it for |
|---|---|---|---|
| `ARG` | Build time only | Yes, potentially in Docker history | Build versions, build flags |
| `ENV` | Build time and runtime | Yes, in image configuration | Default values like `PORT` |
| `-e KEY=value` | Runtime only | No, not stored in image | Per-container environment settings |
| `--env-file .env` | Runtime only | No, provided the file stays outside the image | Multiple variables, local development |

#### 1. ARG (Build-time Variables)

- Used during Docker image build.
- Declared using `ARG` in the Dockerfile.
- Available only during the build process unless explicitly persisted.
- Useful for build arguments such as application versions or build flags.

Example:

```dockerfile
ARG APP_VERSION=1.0
RUN echo "Building version $APP_VERSION"
```

Build command:

```bash
docker build --build-arg APP_VERSION=2.0 -t myapp .
```

#### 2. ENV (Environment Variables)

- Available during image build and container runtime.
- Values are stored in the image configuration.
- Useful for defining default application settings.

Example:

```dockerfile
ENV PORT=8000
ENV APP_ENV=development
```

Override at runtime:

```bash
docker run -e PORT=9000 myapp
```

#### 3. Runtime Variables using -e

- Pass environment variables when starting a container.
- Does not require rebuilding the Docker image.
- Useful for environment-specific configuration.

Example:

```bash
docker run -d \
  -e APP_ENV=production \
  -e PORT=9000 \
  myapp
```

#### 4. Runtime Variables using --env-file

- Pass multiple environment variables through a file.
- Useful for local development and managing multiple configurations.
- Keep the `.env` file outside the Docker image.

Example `.env`:

```env
APP_ENV=development
PORT=8000
DATABASE_URL=postgresql://localhost:5432/mydb
```

Run container:

```bash
docker run --env-file .env myapp
```

#### 5. Same Image, Different Environments

The same Docker image can run in development, staging, and production with different environment variables.

```bash
# Development
docker run --env-file .env.dev myapp

# Staging
docker run --env-file .env.staging myapp

# Production
docker run --env-file .env.prod myapp
```

**Key takeaway:**

- `ARG` → Build-time configuration.
- `ENV` → Default configuration stored in the image.
- `-e` → Pass individual runtime variables.
- `--env-file` → Pass multiple runtime variables.

**Important for LLMOps / DevOps interviews:**

The same Docker image should be promoted across development, staging, and production. Only the runtime configuration should change.

This ensures consistency and avoids rebuilding different images for different environments.

**Security note:** Never store passwords, API keys, database credentials, or LLM provider API keys in `ARG` or `ENV` inside the image. Use a secrets manager or secure runtime secret injection instead.


### Docker Secrets Management (LLMOps & Production Best Practices)

**Core Rule:** Never hardcode or bake sensitive credentials (like LLM API keys, database passwords, or private registry tokens) into a Docker image.

#### 1. What to Avoid (Anti-Patterns)
Never use the following instructions for sensitive data in a `Dockerfile`:
* `ENV OPENAI_API_KEY=sk-...` (Persists in the final image metadata and environment).
* `ARG TOKEN=abc123` (Visible in plain text via `docker history`).
* `COPY .env /app/.env` (Bakes the secret file directly into the image filesystem).
* `RUN echo $KEY > key.txt` (Leaves the secret exposed in the build cache).

#### 2. Why This Matters (The Security Risk)
* **Image Layers Are Readable:** Anyone with pull access to the image registry can inspect the image history (`docker history`) or extract its filesystem layers to read baked-in secrets.
* **Deletion Does Not Erase History:** Even if you delete a secret file in a subsequent `RUN rm` step, the file still permanently exists in the previous immutable layer of the image.

#### 3. Production Solutions (How to Handle Secrets Properly)
* **At Runtime (Application Secrets):** Inject secrets dynamically when starting the container rather than storing them in the image.
  * *Local Development:* Pass an environment file at runtime using `docker run --env-file .env <image>`.
  * *Production / Orchestration:* Inject secrets from a secure secret manager or orchestrator—such as **Kubernetes Secrets** (mounted as environment variables or volumes in EKS), **AWS Secrets Manager**, or **CI/CD credential stores** (like Jenkins Credentials or GitHub Actions Secrets).
* **At Build-Time (Private Package/Repo Access):** If a secret is strictly needed during the build step (e.g., authenticating to a private PyPI index), use **Docker BuildKit secret mounts**, which expose the secret temporarily without saving it to any image layer:
  ```dockerfile
  RUN --mount=type=secret,id=tok \
      pip install --index-url https://\$(cat /run/secrets/tok)@https://private-repo.com my-package
  ```

### Harden the Container at Runtime

Runtime hardening reduces the impact of a compromised container by restricting filesystem access, Linux capabilities, privileges, and resource usage.

#### 1. Run Container with Security Restrictions

```bash
docker run -d --name rag \
  --read-only \
  --tmpfs /tmp \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --memory 512m \
  --cpus 1 \
  -p 127.0.0.1:8000:8000 \
  --env-file .env \
  llmops-rag:0.1.0
```

#### 2. Important Security Options

| Option | Purpose |
|---|---|
| `--read-only` | Prevents modifications to the container's root filesystem. |
| `--tmpfs /tmp` | Provides temporary writable storage for `/tmp`. |
| `--cap-drop ALL` | Removes unnecessary Linux capabilities. |
| `--security-opt no-new-privileges` | Prevents processes from gaining additional privileges. |
| `--memory 512m` | Limits container memory to 512 MB. |
| `--cpus 1` | Limits container CPU usage to 1 CPU. |
| `-p 127.0.0.1:8000:8000` | Exposes the application only on localhost. |

#### 3. Why Run as Non-Root?

- The Dockerfile already sets `USER app`.
- If the application is compromised, the attacker operates as an unprivileged user inside the container rather than root.
- This reduces the potential impact of container compromise.

#### 4. Kubernetes Equivalent

Kubernetes enforces the same security principle using `runAsNonRoot: true`.

**Interview takeaway:**

Container hardening follows the principle of least privilege: run as a non-root user, restrict filesystem writes, drop unnecessary capabilities, prevent privilege escalation, and enforce CPU and memory limits.

### Docker HEALTHCHECK: Is It Actually Working?

`HEALTHCHECK` monitors whether an application inside a container is responding correctly.

#### 1. Configure HEALTHCHECK in Dockerfile

```dockerfile
HEALTHCHECK --interval=15s \
  --timeout=3s \
  --start-period=10s \
  --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)"
```

#### 2. HEALTHCHECK Parameters

| Parameter | Meaning |
|---|---|
| `--interval=15s` | Run health check every 15 seconds. |
| `--timeout=3s` | Health check fails if it takes longer than 3 seconds. |
| `--start-period=10s` | Allow 10 seconds for application startup. |
| `--retries=3` | Mark container unhealthy after 3 consecutive failures. |

#### 3. Health Status

Docker maintains three health states:

- `starting` → Application is within its startup period or health checks are pending.
- `healthy` → Health check is succeeding.
- `unhealthy` → Health check has failed the configured number of consecutive times.

Check health status:

```bash
docker ps
````

Get exact health status:

```bash
docker inspect --format '{{.State.Health.Status}}' rag
```

#### 4. Design Best Practices

- `/health` → Lightweight liveness endpoint that checks whether the application is responding.
- `/ready` → Readiness endpoint that checks whether dependencies like Qdrant are available.
- Use Python's `urllib` instead of `curl` when slim Docker images do not include curl.
- `start-period` gives the application time to initialize before failures count toward the retry limit.
- Docker reports container health status but does not automatically restart an unhealthy container.

**Interview takeaway:**

`HEALTHCHECK` detects application health, not just whether the container process is running. Docker reports `starting`, `healthy`, or `unhealthy`, but health status alone does not trigger an automatic restart.

### Trivy: Scan Before You Ship

Trivy is a vulnerability scanner used to identify security risks in container images, dependencies, secrets, and configuration files before deployment.

#### 1. What Does Trivy Scan?

| Scan Type | What It Checks |
|---|---|
| OS Packages | Vulnerabilities in Debian or Alpine packages from the base image. |
| Language Dependencies | Vulnerabilities in Python packages from `requirements.txt`. |
| Secrets | Accidentally exposed API keys, passwords, and tokens in files. |
| Misconfigurations | Risky Dockerfile and Kubernetes configurations. |

#### 2. Severity Levels

Trivy classifies findings into four main severity levels:

- `LOW` → Low-risk vulnerabilities.
- `MEDIUM` → Moderate security risks.
- `HIGH` → Serious security vulnerabilities.
- `CRITICAL` → Severe vulnerabilities requiring immediate attention.

#### 3. Scan Docker Image

```bash
trivy image llmops-rag:0.1.0
```

Scan only HIGH and CRITICAL vulnerabilities:

```bash
trivy image --severity HIGH,CRITICAL llmops-rag:0.1.0
```

Fail the build if HIGH or CRITICAL vulnerabilities are found:

```bash
trivy image \
  --exit-code 1 \
  --severity HIGH,CRITICAL \
  llmops-rag:0.1.0
```

#### 4. CI/CD Best Practice

- Scan the image before pushing it to the container registry.
- Prioritize HIGH and CRITICAL vulnerabilities that have available fixes.
- Fix vulnerabilities by updating vulnerable packages or using patched base images.
- Integrate Trivy into CI/CD so vulnerable images do not reach production.

**Interview takeaway:**

Trivy shifts security scanning left by detecting vulnerabilities during the build pipeline rather than after deployment.

Most teams configure CI/CD to fail on HIGH and CRITICAL vulnerabilities with available fixes, using a defined exception policy for accepted risks.

### Running Trivy and Reading the Report

Trivy can scan container images and project files to identify vulnerabilities, exposed secrets, and security misconfigurations.

#### 1. Scan Everything in a Docker Image

```bash
trivy image llmops-rag:0.1.0
```

Displays all detected vulnerabilities, including LOW, MEDIUM, HIGH, and CRITICAL findings.

#### 2. Apply a Security Gate

```bash
trivy image --severity HIGH,CRITICAL \
  --ignore-unfixed \
  --exit-code 1 \
  llmops-rag:0.1.0
```

- `--severity HIGH,CRITICAL` → Report only HIGH and CRITICAL vulnerabilities.
- `--ignore-unfixed` → Ignore vulnerabilities without an available fix.
- `--exit-code 1` → Return exit code 1 if matching findings exist.

#### 3. Scan the Project Folder

```bash
trivy fs --scanners vuln,secret,misconfig .
```

Scans the current project directory for:

- `vuln` → Vulnerable software dependencies.
- `secret` → Exposed API keys, passwords, and tokens.
- `misconfig` → Insecure configuration in Dockerfiles and Kubernetes manifests.

#### 4. How to Read a Trivy Finding

| Field | Meaning |
|---|---|
| Library | Name of the vulnerable package. |
| Vulnerability | CVE identifier associated with the vulnerability. |
| Installed Version | Currently installed package version. |
| Fixed Version | Version containing the available security fix. |
| Severity | LOW, MEDIUM, HIGH, or CRITICAL. |
| References | Links to vulnerability details and remediation guidance. |

#### 5. Understanding Exit Codes

- `Exit code 0` → No findings matched the configured failure threshold.
- `Exit code 1` → Matching findings were detected; the CI pipeline can fail.

#### 6. CI/CD Integration

A typical security workflow:

1. Build the Docker image.
2. Run Trivy image scan.
3. Check HIGH and CRITICAL vulnerabilities with available fixes.
4. Fail the pipeline if the security gate is violated.
5. Push and deploy only approved images.

**Interview takeaway:**

Trivy acts as a security gate in CI/CD. The pipeline uses its exit code to prevent images with vulnerabilities above the configured threshold from being released.

**Important:** Exit code 0 does not guarantee an image is vulnerability-free. It only means no findings matched the configured scan and failure criteria.

### What to Do with Trivy Findings

Follow this security workflow to identify, fix, and verify vulnerabilities before shipping a Docker image.

#### 1. Vulnerability Remediation Workflow

```text
Build → Scan → Triage → Fix → Rebuild → Rescan → Push
```

1. **Build:** Build the Docker image.
2. **Scan:** Run `trivy image` to identify vulnerabilities.
3. **Triage:** Check severity, affected packages, and whether a fix is available.
4. **Fix:** Update vulnerable packages or the base image.
5. **Rebuild:** Build a new Docker image with the fixes.
6. **Rescan:** Run Trivy again to verify that vulnerabilities are resolved.
7. **Push:** Push the approved image to the container registry.

#### 2. How to Handle Different Findings

| Finding | Action |
|---|---|
| Base image CVE | Move to a newer slim tag or rebuild with patched OS packages. |
| Python dependency CVE | Update the pinned version in `requirements.txt`, rerun tests and the evaluation gate. |
| No fix available | Document it in `.trivyignore` with a justification and review date. |

#### 3. Rescan After Fixing

```bash
# Rebuild image
docker build -t llmops-rag:0.1.1 .

# Rescan image
trivy image \
  --severity HIGH,CRITICAL \
  --ignore-unfixed \
  --exit-code 1 \
  llmops-rag:0.1.1

# Run application tests and evaluation gate
pytest
```

Only push the image after it passes the required security and testing gates.

#### 4. Important Best Practices

- Never assume updating a package automatically fixes the vulnerability; always rescan.
- Keep dependency versions pinned.
- Document accepted vulnerabilities in `.trivyignore` with reasons and review dates.
- Avoid blindly ignoring vulnerabilities just to make the pipeline pass.
- Scan the final image that will actually be deployed.

**Interview takeaway:**

Trivy scanning is not a one-time activity. Every fix requires rebuilding and rescanning the image to verify remediation before pushing it to the registry.

### Tag and Push Docker Image to a Registry

A container registry stores Docker images so they can be pulled and deployed across different environments.

Example: GitHub Container Registry (GHCR).

#### 1. Authenticate with GHCR

Log in using a Personal Access Token (PAT), not your GitHub password.

```bash
echo "$GHCR_TOKEN" | docker login ghcr.io \
  -u YOUR_USER \
  --password-stdin
```

- Create a GitHub Personal Access Token with package write permissions.
- Store the token securely in a password manager or secrets manager.
- Use `--password-stdin` to avoid exposing the token in shell history or command arguments.

#### 2. Tag the Docker Image

A single Docker image can have multiple tags.

```bash
# Version tag
docker tag llmops-rag:0.1.0 \
  ghcr.io/YOUR_USER/llmops-rag:0.1.0

# Version + Git commit for traceability
docker tag llmops-rag:0.1.0 \
  ghcr.io/YOUR_USER/llmops-rag:0.1.0-a1b2c3d
```

#### 3. Push Image to Registry

```bash
docker push ghcr.io/YOUR_USER/llmops-rag:0.1.0

docker push ghcr.io/YOUR_USER/llmops-rag:0.1.0-a1b2c3d
```

#### 4. Docker Image Tagging Best Practices

| Tag | Purpose |
|---|---|
| `0.1.0` | Semantic version for releases. |
| `0.1.0-a1b2c3d` | Version + Git commit for traceability. |
| `latest` | Points to a mutable image tag; avoid relying on it in production. |
| Image digest | Identifies an exact image using its content hash. |

#### 5. Verify the Image

```bash
docker pull ghcr.io/YOUR_USER/llmops-rag:0.1.0

docker image inspect \
  ghcr.io/YOUR_USER/llmops-rag:0.1.0
```

#### 6. Important Concepts

- **Version tag:** Identifies a specific application release.
- **Commit tag:** Helps trace an image back to its source code.
- **Latest tag:** Can point to different images over time.
- **Digest:** Provides immutable image identification.

Example of pulling an image using its digest:

```bash
docker pull ghcr.io/YOUR_USER/llmops-rag@sha256:IMAGE_DIGEST
```

**Interview takeaway:**

Build, scan, test, tag, and push the approved Docker image to a registry. Use version and commit-based tags for traceability, and digest pinning for exact image identification in production.

### Docker Troubleshooting: When Something Breaks

Common Docker issues, their likely causes, and commands to investigate them.

#### 1. Common Problems and Solutions

| Symptom | Likely Cause | How to Check / Fix |
|---|---|---|
| Container exits immediately | Wrong `CMD` or missing file in final image stage. | `docker logs rag` |
| Permission denied | Files owned by root while running as non-root `app`. | Use `COPY --chown=app:app` |
| Cannot reach Qdrant | Using `localhost` instead of the service name or containers are on different networks. | `docker network inspect` |
| Read-only filesystem error | Application writes outside `/tmp`. | Use `--tmpfs /tmp` or configure writable storage. |
| Container marked unhealthy | Wrong port, endpoint path, or failing health check. | `docker inspect rag` |

#### 2. Useful Troubleshooting Commands

```bash
# Check container status
docker ps -a

# Check application logs
docker logs rag

# Follow logs continuously
docker logs -f rag

# Inspect container configuration and state
docker inspect rag

# Check health status
docker inspect --format '{{.State.Health.Status}}' rag

# Execute a shell inside a running container
docker exec -it rag sh

# Inspect Docker networks
docker network inspect NETWORK_NAME

# Check port mappings
docker port rag
```

#### 3. Important Fixes

**Permission issues:**

```dockerfile
COPY --chown=app:app . /app
USER app
```

**Container communication:**

Use the service name instead of `localhost` when communicating between containers on the same Docker network.

```text
QDRANT_URL=http://qdrant:6333
```

**Read-only filesystem:**

```bash
docker run --read-only --tmpfs /tmp ...
```

#### 4. Recommended Troubleshooting Order

1. **Logs:** Check `docker logs rag` for startup errors and exceptions.
2. **Ports and bind address:** Verify port mapping and ensure the application listens on `0.0.0.0`, not just `127.0.0.1`, inside the container.
3. **Container inspection:** Check configuration, exit code, and health status using `docker inspect`.
4. **Shell access:** Use `docker exec -it rag sh` to investigate files, permissions, and environment variables inside a running container.
5. **Network:** Inspect Docker networks and verify service-to-service connectivity.

**Interview takeaway:**

Start with container logs, then verify port mapping and bind address, inspect container configuration, and finally use `docker exec` and network inspection to isolate the issue.

**Q1. In a multi-stage build, what happens to the builder stage?**

The builder stage is not included in the final image unless explicitly copied into it. Only selected artifacts are copied from the builder stage using `COPY --from=builder`. This keeps the production image smaller and reduces its attack surface.

**Q2. Which mount type should hold Qdrant's data?**

Already covered by the Docker volume concept: use a **named volume** for persistent Qdrant data.

```
docker run -v qdrant_data:/qdrant/storage qdrant/qdrant
```

**Q3. How does the app reach Qdrant on a user-defined network?**

Already covered: use the container/service name as the hostname.

**Q4. Why does deleting a secret in a later RUN not make it safe?**

Docker creates a separate image layer for each `RUN` instruction. Deleting a secret in a later layer does not remove it from the previous layer, so it may still be recoverable from the image.

**Q5. What does a typical Trivy gate fail on?**

Already covered: HIGH and CRITICAL vulnerabilities with available fixes, configured using `--severity HIGH,CRITICAL --ignore-unfixed --exit-code 1`.

---

### 1. Why Docker Compose?

Docker Compose is used to define and run multi-container applications using a single YAML configuration file.

Without Compose, we manually create networks, volumes, and containers using multiple `docker run` commands.

With Compose, the complete application stack is defined in `compose.yaml` and started with one command.

#### Without Docker Compose

```bash
# Create network
docker network create llmnet

# Create volume
docker volume create qdrant_data

# Start Qdrant
docker run -d --network llmnet \
  --name qdrant \
  -v qdrant_data:/qdrant/storage \
  qdrant/qdrant:v1.12.4

# Start application
docker run -d --network llmnet \
  --env-file .env \
  -p 8000:8000 \
  llmops-rag:0.1.0
```

#### With Docker Compose

```bash
# Copy environment template
cp .env.example .env

# Build and start all services
docker compose up -d --build

# Stop and remove containers and networks
docker compose down
```

#### Benefits of Docker Compose

- Defines the entire application stack in one file.
- Automatically creates networks and named volumes.
- Makes the environment repeatable across developers and CI/CD.
- Keeps infrastructure configuration version-controlled in Git.
- Reduces errors caused by manually running multiple Docker commands.

**Interview takeaway:**

Docker Compose simplifies multi-container applications by defining services, networks, volumes, and configurations in a single YAML file.

---

### 2. Our LLMOps Multi-Service Architecture

Our local RAG application consists of four main services.

| Service | Responsibility | Port |
|---|---|---|
| App | FastAPI RAG application | 8000 |
| Qdrant | Vector database for embeddings | 6333 |
| Langfuse | LLM observability and tracing UI | 3000 |
| Langfuse DB | PostgreSQL database for Langfuse | Internal |

#### Architecture

```text
                 Docker Compose Network
                       llmops_default

       ┌──────────────────────────────────┐
       │                                  │
       │  ┌──────────────┐                │
       │  │  FastAPI App │                │
       │  │  Port 8000   │                │
       │  └──────┬───────┘                │
       │         │                        │
       │         ▼                        │
       │  ┌──────────────┐                │
       │  │   Qdrant     │                │
       │  │   Port 6333  │                │
       │  └──────────────┘                │
       │                                  │
       │  ┌──────────────┐                │
       │  │  Langfuse    │                │
       │  │  Port 3000   │                │
       │  └──────┬───────┘                │
       │         │                        │
       │         ▼                        │
       │  ┌──────────────┐                │
       │  │ PostgreSQL   │                │
       │  │  Internal    │                │
       │  └──────────────┘                │
       │                                  │
       └──────────────────────────────────┘
```

- App communicates with Qdrant using the Docker service name.
- Langfuse uses PostgreSQL for persistent application data.
- Ports 8000, 6333, and 3000 can be published to the host.
- The PostgreSQL database can remain internal to the Docker network.

**Interview takeaway:**

A typical LLMOps stack uses separate containers for the API, vector database, and observability platform. Docker Compose manages their communication and lifecycle.

---

### 3. YAML Basics

YAML is a human-readable data serialization format commonly used for Docker Compose and Kubernetes configuration.

It supports three basic data structures.

#### Scalar

A single value.

```yaml
name: amit
city: pune
```

#### List

A collection of values.

```yaml
fruits:
  - apple
  - banana
  - guava
```

#### Map

Key-value pairs.

```yaml
user:
  name: amit
  city: pune
  phone: 1234567890
```

**Important:** YAML uses indentation to represent hierarchy. Use consistent spaces and avoid tabs.

---

### 4. Anatomy of a Docker Compose File

A Compose file defines the services and resources required to run an application.

| Top-Level Key | Purpose | Example |
|---|---|---|
| `name` | Defines the Compose project name. | `llmops` |
| `services` | Defines containers to run. | `app`, `qdrant`, `langfuse` |
| `volumes` | Defines persistent storage. | `qdrant_data` |
| `networks` | Defines custom networks. | `llmops_network` |
| `configs` | Provides non-sensitive configuration files. | Application configuration |
| `secrets` | Provides sensitive data to services. | API keys and passwords |

**Note:** Compose v2 does not require the old top-level `version` key.

---

### 5. Important Docker Compose Service Keys

These are the commonly used keys inside a Compose service definition.

| Key | Purpose | Example |
|---|---|---|
| `image` | Specifies the Docker image. | `qdrant/qdrant:v1.12.4` |
| `build` | Builds an image from a Dockerfile. | `build: .` |
| `ports` | Publishes container ports to the host. | `"8000:8000"` |
| `environment` | Sets environment variables. | `QDRANT_URL: http://qdrant:6333` |
| `env_file` | Loads variables from an environment file. | `env_file: .env` |
| `volumes` | Mounts persistent storage. | `qdrant_data:/qdrant/storage` |
| `depends_on` | Defines service dependencies and startup conditions. | `condition: service_healthy` |
| `healthcheck` | Checks whether a service is healthy. | HTTP health endpoint |
| `restart` | Defines container restart behavior. | `unless-stopped` |

---

### 6. Docker Compose YAML Example

A basic Compose configuration for a FastAPI application and Qdrant.

```yaml
name: llmops

services:
  app:
    build: .
    ports:
      - "8000:8000"

    env_file:
      - .env

    environment:
      QDRANT_URL: http://qdrant:6333

    depends_on:
      qdrant:
        condition: service_healthy

  qdrant:
    image: qdrant/qdrant:v1.12.4

    volumes:
      - qdrant_data:/qdrant/storage

volumes:
  qdrant_data:
```

#### Important points

- `build: .` builds the application using the Dockerfile in the current directory.
- `env_file` loads application environment variables.
- `environment` sets or overrides individual variables.
- `QDRANT_URL` uses the service name `qdrant`, not `localhost`.
- `depends_on` with `service_healthy` makes the application wait for Qdrant's health check.
- `qdrant_data` persists vector database data.

---

### 7. Docker Compose Commands

| Command | Purpose |
|---|---|
| `docker compose up -d --build` | Build images and start all services in the background. |
| `docker compose ps` | List services with their current state and health. |
| `docker compose logs -f app` | Follow application logs. |
| `docker compose logs -f` | Follow logs from all services. |
| `docker compose exec app sh` | Open a shell inside a running application container. |
| `docker compose restart app` | Restart a specific service. |
| `docker compose config` | Display the final merged Compose configuration. |
| `docker compose down` | Stop and remove containers and networks. |
| `docker compose down -v` | Also delete named volumes and their data. |

#### Important difference: down vs down -v

| Command | Containers | Networks | Volumes |
|---|---|---|---|
| `docker compose down` | Removed | Removed | Kept |
| `docker compose down -v` | Removed | Removed | Deleted |
| `docker compose stop` | Stopped | Kept | Kept |

**Interview takeaway:**

`docker compose down` preserves named volume data, whereas `docker compose down -v` deletes it. Always verify persistent data before using `-v`.

---

### 8. Docker Compose Networking: Services Find Each Other

Docker Compose automatically creates a default network for the project.

Each service gets a DNS name based on its service name.

For example:

```text
Application → Qdrant
http://qdrant:6333
```

#### How service communication works

- Compose creates a default network for the project.
- Each service name becomes a DNS hostname.
- Containers on the same network can communicate using service names.
- Container ports are accessible internally without publishing them to the host.
- Use the container port for internal communication, not the published host port.

#### Important URLs

| From | Destination | Address |
|---|---|---|
| App container | Qdrant | `http://qdrant:6333` |
| Host browser | Langfuse | `http://localhost:3000` |
| Host browser | FastAPI | `http://localhost:8000` |
| App container | Its own API | `http://localhost:8000` |

#### ports vs expose

- `ports` publishes a container port to the host machine.
- `expose` documents a port for other containers.
- Containers on the same network can communicate without publishing ports.

**Interview takeaway:**

Inside Docker Compose, containers communicate using service names and container ports. Never use `localhost` to reach another container.

---

### 9. depends_on: Start Order Done Right

`depends_on` controls the startup order of dependent services.

However, starting a container does not mean the application inside it is ready.

#### Short Form: Not Enough

```yaml
services:
  app:
    depends_on:
      - qdrant
```

This only waits for the Qdrant container to start.

It does not wait for Qdrant to become ready to accept requests.

#### Long Form: Wait for Health

```yaml
services:
  app:
    depends_on:
      qdrant:
        condition: service_healthy
```

Now the application waits until Qdrant passes its health check.

#### depends_on Conditions

| Condition | Meaning |
|---|---|
| `service_started` | Waits until the dependency container has started. |
| `service_healthy` | Waits until the dependency health check passes. |
| `service_completed_successfully` | Waits until a one-time job exits successfully with code 0. |

**Interview takeaway:**

Short-form `depends_on` only handles startup order. Use `service_healthy` when the application must wait for a dependency to become ready.

---

### 10. Health Checks for Each Service

Health checks verify whether an application or service is actually working.

Different services may require different health-check commands.

| Service | Health Check | Reason |
|---|---|---|
| App | Python `urllib` calling `/health` | Slim Python image may not contain curl. |
| Qdrant | Bash `/dev/tcp` checking `/readyz` | Uses available shell functionality when curl is absent. |
| Langfuse DB | `pg_isready -U langfuse` | PostgreSQL image includes this utility. |

#### Example: PostgreSQL Health Check

```yaml
services:
  langfuse-db:
    image: postgres

    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U langfuse"]
      interval: 5s
      timeout: 3s
      retries: 10
      start_period: 10s
```

#### Important Health Check Parameters

| Parameter | Purpose |
|---|---|
| `test` | Command used to check service health. |
| `interval` | How frequently the check runs. |
| `timeout` | Maximum time allowed for a health check. |
| `retries` | Consecutive failures before marking unhealthy. |
| `start_period` | Grace period for application startup. |

**Interview takeaway:**

A container can be running but its application may not be ready. Health checks verify actual service readiness and can be used with `depends_on`.

---

### 11. Docker Restart Policies

Restart policies define how Docker handles containers that exit unexpectedly.

| Policy | Behavior | Use Case |
|---|---|---|
| `no` | Never automatically restart. This is the default. | One-time jobs |
| `on-failure` | Restart only when the container exits with a non-zero code. | Batch tasks |
| `unless-stopped` | Restart unless manually stopped. | Long-running services |
| `always` | Always restart, including after a manual stop when the Docker daemon restarts. | Special cases |

#### Example

```yaml
services:
  app:
    build: .
    restart: unless-stopped
```

#### Two Layers of Resilience

1. Health-gated startup ensures dependencies are ready during the initial startup.
2. Restart policies and application-level client retries help handle crashes and temporary outages later.

**Important:** Docker restart policies do not automatically restart a container merely because its health status becomes `unhealthy`.

---

### 12. Configuration: .env, env_file and environment

Docker Compose supports multiple mechanisms for configuration.

| Mechanism | Purpose | Example |
|---|---|---|
| `.env` | Supplies values for variable substitution in the Compose file. | `${LITELLM_MASTER_KEY}` |
| `env_file` | Loads variables into the container environment. | `env_file: .env` |
| `environment` | Sets or overrides individual container variables. | `QDRANT_URL: http://qdrant:6333` |
| `${VAR:-default}` | Provides a fallback when a variable is unset or empty. | `${HF_TOKEN:-}` |

#### Example

```yaml
services:
  app:
    env_file:
      - .env

    environment:
      QDRANT_URL: http://qdrant:6333
      APP_ENV: production
```

#### Important Precedence Rule

`environment` takes precedence over `env_file` when both define the same variable.

- Use `env_file` for shared environment defaults.
- Use `environment` for service-specific overrides.
- Use `.env` for Compose variable substitution.

**Interview takeaway:**

`.env` and `env_file` are not the same. `.env` supplies values to Compose interpolation, while `env_file` injects variables into the container.

---

### 13. Keep Secrets Out of Git and Docker Images

Secrets such as API keys, database passwords, and access tokens must not be committed to Git or accidentally included in Docker images.

#### Best Practices

- Commit `.env.example`, never the actual `.env` file.
- Add `.env` to `.gitignore` and `.dockerignore`.
- Never hard-code production passwords in shared Compose configurations.
- Rotate any secret that was accidentally committed.
- Use a secret manager or secure secret injection mechanism for production.

#### .gitignore

```gitignore
.env
.env.*
!.env.example
secrets/
```

#### .dockerignore

```dockerignore
.env
.env.*
secrets/
.git
```

#### Docker Compose Secrets

Compose supports mounting secrets as files inside containers.

```yaml
services:
  app:
    image: llmops-rag:0.1.0
    secrets:
      - api_key

secrets:
  api_key:
    file: ./secrets/api_key.txt
```

Inside the container, the secret is mounted at:

```text
/run/secrets/api_key
```

The application reads the secret from the file instead of using an environment variable.

**Interview takeaway:**

Keep secrets out of source control and container images. Use Compose secrets for file-based injection in local Compose environments and a suitable secrets manager in production.

---

### 14. Persistence in Docker Compose

Containers are temporary, but application data often needs to survive container removal.

Docker named volumes provide persistent storage.

#### Example: Qdrant Named Volume

```yaml
services:
  qdrant:
    image: qdrant/qdrant:v1.12.4

    volumes:
      - qdrant_data:/qdrant/storage

volumes:
  qdrant_data:
```

Here:

- `qdrant_data` is the named volume.
- `/qdrant/storage` is the storage path inside the container.
- Qdrant data survives container recreation and `docker compose down`.

#### Volume Behavior

| Command | Container | Volume Data |
|---|---|---|
| `docker compose stop` | Stopped | Preserved |
| `docker compose down` | Removed | Preserved |
| `docker compose down -v` | Removed | Deleted |

#### Backup a Named Volume

```bash
docker run --rm \
  -v qdrant_data:/data \
  -v "$(pwd)":/backup \
  alpine \
  tar czf /backup/qdrant.tgz /data
```

This creates a compressed backup of the named volume.

**Interview takeaway:**

Use named volumes for persistent data such as vector database collections and PostgreSQL storage. Removing a container should not mean losing application data.

---

### 15. Multiple Compose Files: Base + Overlays

Compose supports multiple YAML files to extend or override the base configuration.

This helps manage different environments and optional services.

#### Example Structure

```text
docker-compose.yml
docker-compose.gateway.yml
docker-compose.gpu.yml
docker-compose.monitoring.yml
```

#### Run Base Configuration

```bash
docker compose up -d
```

#### Run Base + Gateway Overlay

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.gateway.yml \
  up -d
```

#### Example Use Cases

| File | Purpose |
|---|---|
| Base | App, Qdrant and Langfuse |
| Gateway overlay | LiteLLM and its database |
| GPU overlay | vLLM model server |
| Monitoring overlay | Prometheus and Grafana |

#### Compose Merge Rules

- Later files override single values and add new configuration keys.
- Lists such as ports and volumes may be combined.
- Always inspect the final merged configuration.
- Profiles can be used for optional services.

#### Inspect Merged Configuration

```bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.gateway.yml \
  config
```

#### Alternative: Compose Profiles

```bash
docker compose --profile gpu up -d
```

**Interview takeaway:**

Compose overlays allow teams to maintain a clean base configuration and add optional services such as gateways, GPU model servers, and monitoring without duplicating the entire stack.

---

### 16. Resource Limits: Protect the Host

Resource limits prevent one container from consuming excessive host resources.

They are especially important when running multiple LLMOps services on the same machine.

#### Example: CPU and Memory Limits

```yaml
services:
  app:
    build: .

    deploy:
      resources:
        limits:
          cpus: "1.0"
          memory: 512M

        reservations:
          memory: 256M
```

#### Limits vs Reservations

| Configuration | Meaning |
|---|---|
| `limits.memory` | Maximum memory available to the container. |
| `limits.cpus` | Maximum CPU capacity available to the container. |
| `reservations.memory` | Minimum memory reservation, not a maximum cap. |

#### What Happens When Limits Are Exceeded?

| Resource | Behavior |
|---|---|
| Memory | Container may be killed by the OOM killer, commonly exiting with code 137. |
| CPU | Container is throttled and runs slower. |
| Reservation | Provides a resource reservation, not a hard upper limit. |

#### Monitor Resource Usage

```bash
# Live resource usage
docker stats

# Check whether the container was OOM-killed
docker inspect rag \
  --format '{{.State.OOMKilled}}'
```

#### Best Practices

- Measure actual resource usage before setting limits.
- Avoid guessing memory requirements.
- Monitor CPU and memory under realistic workloads.
- Apply appropriate limits to application and model-serving containers.

**Interview takeaway:**

CPU and memory limits protect the host from resource starvation. Memory exhaustion can cause OOM kills, while CPU limits cause throttling.

Kubernetes supports similar resource limits and requests.

---

### 17. GPU Containers

GPU containers allow applications such as vLLM to access NVIDIA GPUs for model inference.

#### Required Components

| Component | Responsibility |
|---|---|
| NVIDIA GPU | Physical GPU installed on the host. |
| NVIDIA Driver | Enables communication with the GPU. |
| NVIDIA Container Toolkit | Allows Docker containers to access NVIDIA GPUs. |
| `nvidia-smi` | Verifies GPU availability and utilization. |

#### Test GPU Access

```bash
docker run --rm --gpus all \
  nvidia/cuda:12.4.1-base-ubuntu22.04 \
  nvidia-smi
```

If the GPU is configured correctly, `nvidia-smi` displays GPU information from inside the container.

#### Docker Compose GPU Configuration

```yaml
services:
  vllm:
    image: vllm/vllm-openai:latest

    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

#### Important Notes

- The NVIDIA driver must be installed on the host.
- NVIDIA Container Toolkit must be configured.
- Docker must be able to expose the GPU to the container.
- GPU access must be verified from inside the container.
- Docker Desktop on macOS cannot pass an Apple GPU through to Linux containers as an NVIDIA GPU.

If no compatible GPU is available, use cloud GPU environments such as Google Colab or Kaggle.

**Interview takeaway:**

GPU containers require host GPU drivers and the NVIDIA Container Toolkit. Docker provides GPU access, while the application framework uses the exposed GPU for inference.

---

### 18. Langfuse in an LLMOps Stack

Langfuse is an observability platform used to monitor and trace LLM application requests.

#### What Langfuse Provides

- Traces for individual requests.
- Visibility into retrieval, prompts, and generated answers.
- Latency tracking for LLM calls.
- Token usage tracking.
- Prompt version tracking.
- Foundation for monitoring LLM quality and performance.

#### Basic Setup

1. Open Langfuse at `http://localhost:3000`.
2. Create an account and project.
3. Generate public and secret API keys.
4. Add the keys to the application's `.env` file.
5. Restart the application.

#### Why It Matters in LLMOps

A RAG application involves multiple operations, including retrieval, prompt construction, and LLM generation.

Tracing helps identify which operation is slow, expensive, or producing unexpected results.

**Interview takeaway:**

Langfuse provides observability for LLM applications through traces, latency, token usage, and prompt version tracking.

---

### 19. Verify the Complete Stack End to End

After configuring Docker Compose, verify that all services are running and the application works correctly.

#### Step 1: Start the Stack

```bash
docker compose up -d --build
```

#### Step 2: Check Service Status

```bash
docker compose ps
```

Expected: all required services should be running and healthy.

#### Step 3: Check Application Health

```bash
curl localhost:8000/health
```

#### Step 4: Check Application Readiness

```bash
curl localhost:8000/ready
```

The readiness endpoint should return a successful result once Qdrant is available.

#### Step 5: Ingest Documents

```bash
curl -X POST localhost:8000/ingest
```

#### Step 6: Test RAG Chat

```bash
curl -X POST localhost:8000/chat \
  -H 'content-type: application/json' \
  -d '{"question":"What is a Docker image?"}'
```

Expected: an answer with relevant sources.

#### Step 7: Run Smoke Tests

```bash
bash scripts/smoke_test.sh
```

#### Expected Results

- All services are healthy.
- `/health` responds successfully.
- `/ready` becomes true when Qdrant is ready.
- Document ingestion works.
- Chat returns an answer with sources.
- Prompt injection test returns HTTP 400.
- Langfuse displays a trace when API keys are configured.

#### Offline Mode

If an API key is not available, configure:

```env
USE_FAKE_MODELS=true
```

This allows the lab to run using a deterministic stand-in model without requiring a paid LLM API key.

**Interview takeaway:**

Always verify the entire application flow, not just whether Docker containers are running. Test health, readiness, ingestion, retrieval, generation, and observability.

---

### 20. Docker Compose Troubleshooting

Common issues, their likely causes, and commands to investigate them.

| Symptom | Likely Cause | How to Check |
|---|---|---|
| Port already in use | Another process or old container occupies the port. | `docker ps`, `lsof -i :8000` |
| App cannot reach Qdrant | Using `localhost` instead of the service name. | `docker compose config` |
| Service stays unhealthy | Incorrect health-check command or insufficient startup time. | `docker inspect` |
| Container exits with 137 | Memory limit exceeded or OOM kill. | `docker stats` |
| Environment variable is blank | Missing `.env` entry or incorrect `${NAME}` reference. | `docker compose config` |
| Langfuse shows no traces | Missing API keys or application was not restarted. | `docker compose logs app` |

#### Useful Commands

```bash
# Check services
docker compose ps

# Check application logs
docker compose logs app

# Check all service logs
docker compose logs

# Inspect final configuration
docker compose config

# Open shell inside application
docker compose exec app sh

# Check resource usage
docker stats
```

#### Recommended Troubleshooting Order

1. Check service status using `docker compose ps`.
2. Check application and dependency logs.
3. Inspect the merged configuration using `docker compose config`.
4. Enter the container using `docker compose exec`.
5. Check networking, ports, environment variables, and permissions.

**Interview takeaway:**

Start with service status and logs, then inspect the Compose configuration, and finally enter the container to debug the issue.

---

### 21. Lab: Build the Complete Local LLMOps Stack

The goal is to run the FastAPI application, Qdrant, and Langfuse using a single Docker Compose configuration.

#### Implementation Steps

**Step 1: Start**

Create `compose.yaml` with the application and Qdrant using the Docker image from the previous Docker module.

**Step 2: Add Langfuse**

Add Langfuse and its PostgreSQL database with persistent storage.

**Step 3: Configure Health Checks**

Add health checks for the services and use `depends_on` with `service_healthy`.

**Step 4: Set Resource Limits**

Configure CPU and memory limits for the application.

**Step 5: Configure Environment Variables**

Move configuration into `.env` and commit only `.env.example`.

**Step 6: Verify**

Run smoke tests, index documents, test RAG chat, and open Langfuse.

#### Stretch Goals

- Add a Compose profile for an optional service.
- Add a one-shot job that indexes documents during startup.

---

### 22. Checkpoint 1: What to Submit

The completed repository should contain:

| Deliverable | Requirement |
|---|---|
| Dockerfile | Production-quality Dockerfile and `.dockerignore`. |
| Compose file | Starts the app, Qdrant, and Langfuse. |
| `.env.example` | Contains configuration placeholders without real secrets. |
| README | Exact setup and execution commands. |
| Screenshots | Healthy Compose services and Langfuse trace. |
| Image evidence | Before/after image size and Trivy scan summary. |

#### What a Reviewer Looks For

| Area | Expected Evidence |
|---|---|
| It runs | Fresh clone, copy `.env.example`, one command, healthy stack. |
| Image quality | Multi-stage build, non-root user, health check, Trivy summary. |
| Reliability | Health-gated dependencies, restart policy, resource limits. |
| Configuration | Environment variables managed properly and no leaked secrets. |
| Clarity | README explains setup, ports, and verification steps. |

**Interview takeaway:**

A good LLMOps project should be reproducible from a fresh Git clone using one documented command, with secure configuration, persistent storage, health checks, and resource limits.

---

### 23. Quick Interview Questions and Answers

**Q1. Why is short-form `depends_on` not enough for Qdrant?**

Short-form `depends_on` only waits for the Qdrant container to start. It does not guarantee that the Qdrant application is ready to accept requests. Use `condition: service_healthy` with a health check.

**Q2. What address does the app use to reach Qdrant inside Compose?**

The application uses the Qdrant service name and container port:

```text
http://qdrant:6333
```

**Q3. What happens when a container exceeds its memory limit?**

The container may be killed by the OOM killer, commonly resulting in exit code 137.

**Q4. What is the difference between `docker compose down` and `docker compose down -v`?**

- `docker compose down` removes containers and networks but preserves named volumes.
- `docker compose down -v` also deletes named volumes and their stored data.

**Q5. A key is set in both `env_file` and `environment`. Which wins?**

The value specified under `environment` takes precedence over the same variable loaded through `env_file`.

---

### 24. Module 2: Docker Concepts in One View

| Day | Module | Important Concepts |
|---|---|---|
| Day 2 | Docker I | Images, layers, containers, Dockerfile, running and debugging. |
| Day 3 | Docker II | Multi-stage builds, volumes, secrets, hardening, Trivy, registry. |
| Day 4 | Docker III | Compose, multi-service networking, health checks, resource limits, GPU. |

**Overall outcome:**

Build a complete local LLMOps stack that starts with one command and uses small, scanned, production-quality Docker images.

---

### 25. Key Takeaways

1. **One file describes the stack:** Docker Compose makes multi-container applications repeatable and easy to manage.

2. **Gate startup on health:** Use health checks with `depends_on: condition: service_healthy` to wait for dependencies.

3. **Use service names:** Containers communicate through service names on the Compose network, not `localhost`.

4. **Use overlays:** Maintain a clean base Compose file and add optional services using additional configuration files.

5. **Set resource limits:** CPU and memory limits protect the host from resource starvation.

6. **Monitor actual usage:** Use `docker stats` to understand real resource consumption.

7. **Persist important data:** Use named volumes for databases and vector stores.

8. **Secure configuration:** Keep real secrets out of Git and Docker images.

9. **Verify the complete stack:** Test application health, readiness, ingestion, chat, and tracing.

---
## 3. LiteLLM Gateway

---
### 1. What is a LiteLLM Gateway?

A **model gateway** is a central service through which applications send
requests to language models. Instead of every application integrating
separately with OpenAI, Anthropic, a self-hosted vLLM server, or another
provider, applications call one gateway endpoint.

The gateway translates the common request format into the
provider-specific call, sends the request to the selected deployment,
and returns a compatible response to the application.

LiteLLM provides an OpenAI-compatible API for multiple hosted providers
and local model servers. In addition to model access, the gateway can
centralize routing, retries, fallbacks, virtual keys, budgets, rate
limits, cost tracking, and caching.

#### 1.1 Why use a gateway?

Calling model providers directly creates operational problems:

| Problem | Explanation |
|---|---|
| Keys everywhere | Every service may hold a real provider API key. If a service or secret is exposed, the provider account can incur unauthorized spend. |
| Provider lock-in | Provider-specific SDKs, model names, and request code spread throughout the application. Changing providers can require application changes. |
| No fallback | If the selected provider is unavailable or slow, the application may fail instead of using another deployment. |
| No cost visibility | A single provider invoice may not show which application, team, or user caused the spend. |
| Rate-limit surprises | One busy feature can consume a shared quota and affect other applications. |
| Duplicate spend | Repeated identical requests can be sent to the model and billed repeatedly. |

A gateway creates a single control point for these concerns.

#### 1.2 Gateway architecture

``` mermaid
flowchart LR
    A["RAG application"] <-->|"OpenAI-compatible API"| G["LiteLLM Gateway"]
    G --> O["OpenAI hosted model"]
    G --> AN["Anthropic hosted model"]
    G --> V["Local vLLM server"]
    G --> L["Other compatible model API"]
    G <--> DB[("PostgreSQL<br/>keys and spend data")]
```

**Request flow:**

1.  The application sends a chat or embedding request to the LiteLLM
    endpoint.
2.  The application supplies a gateway key and a model alias, such as
    `chat-default`.
3.  LiteLLM looks up the alias in its configuration.
4.  The router selects a configured deployment.
5.  LiteLLM calls the actual provider or local model server.
6.  The gateway returns the response in the compatible API format.
7.  Usage and spend information can be recorded for reporting and
    key-level controls.

---

### 2. What capabilities does a gateway provide?

| Capability | Problem it solves | LiteLLM area shown in the PDF |
|---|---|---|
| Unified API | Provider lock-in and scattered SDKs | OpenAI-compatible `/v1` API |
| Routing and fallback | Outages and slow providers | `router_settings` |
| Virtual keys | Real provider keys distributed across applications | `/key/generate` |
| Budgets and rate limits | Runaway spend and noisy neighbours | `max_budget`, `rpm_limit`, `tpm_limit` |
| Spend tracking | Lack of cost visibility | PostgreSQL, key information and spend logs |
| Caching | Repeated payment for the same request | `litellm_settings.cache` |

A gateway is not just a proxy that forwards HTTP requests. It is also a
control plane for model access, reliability, usage limits, and
operational visibility.

---

### 3. LiteLLM: Python SDK and Proxy Server

LiteLLM is used in two main ways.

#### 3.1 LiteLLM Python SDK

The **Python SDK** provides a common function-call interface for
invoking different model providers from Python code. It is useful when a
script or Python service needs a unified model-call interface.

Conceptual example:

``` python
from litellm import completion

response = completion(
    model="openai/gpt-4o-mini",
    messages=[
        {"role": "user", "content": "Explain what an LLM gateway does."}
    ],
)

print(response.choices[0].message.content)
```

This example illustrates the SDK style of calling a model. The exact
model identifier and provider credentials must match the environment.

#### 3.2 LiteLLM Proxy Server

The **LiteLLM Proxy Server** is a standalone gateway service.
Applications send requests to the proxy, and the proxy manages model
routing, keys, budgets, database-backed usage information, and other
gateway features.

#### 3.3 Why LiteLLM in this bootcamp?

The PDF highlights three reasons:

-   **Open source and self-hosted:** the gateway can run in your own
    environment, keeping provider keys and prompts within the
    infrastructure boundary you control.
-   **OpenAI-compatible API:** applications that already use the OpenAI
    API format can often switch their base URL and key without changing
    their request code.
-   **Hosted and local model support:** the same gateway pattern can
    reach hosted providers and local model servers such as vLLM.

---

### 4. Unified API: keep application code independent of the provider

The application should depend on the gateway interface rather than on a
specific model provider.

#### 4.1 Direct provider call versus gateway call

| Setting | Direct provider call | Through LiteLLM |
|---|---|---|
| `LLM_BASE_URL` | `https://api.openai.com/v1` | `http://litellm:4000/v1` |
| `LLM_API_KEY` | Real provider key | Gateway virtual key or configured gateway key |
| `LLM_MODEL` | `gpt-4o-mini` | `chat-default` |

Example environment configuration when calling a provider directly:

``` dotenv
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-real-provider-key
LLM_MODEL=gpt-4o-mini
```

Example environment configuration when calling through LiteLLM:

``` dotenv
LLM_BASE_URL=http://litellm:4000/v1
LLM_API_KEY=sk-virtual-key
LLM_MODEL=chat-default
```

The application can continue using the same OpenAI-compatible client and
request structure. The important change is that the base URL now points
to LiteLLM, the application uses a gateway key, and it requests a model
alias.

> **Security principle:** The real provider key should remain in the
> gateway environment. It should not be copied into every application
> that needs model access.

##### 4.2 Example using an OpenAI-compatible client

``` python
import os
from openai import OpenAI

client = OpenAI(
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

response = client.chat.completions.create(
    model=os.getenv("LLM_MODEL", "chat-default"),
    messages=[
        {"role": "user", "content": "What is retrieval-augmented generation?"}
    ],
)

print(response.choices[0].message.content)
```

The application code does not need to know which provider serves
`chat-default`. The gateway resolves that alias using its configuration.

---

### 5. Model aliases: ask for a role, not a vendor

A **model alias** is a stable logical name that an application uses
instead of a provider-specific model identifier.

For example, the application can request `chat-default`. LiteLLM maps
that alias to a real deployment such as `openai/gpt-4o-mini`.

``` mermaid
flowchart TD
    APP["Application requests<br/>chat-default"]
    CFG["LiteLLM configuration"]
    M1["Day 5: hosted model<br/>openai/gpt-4o-mini"]
    M2["Day 7: fine-tuned model"]
    M3["Day 8: self-hosted vLLM"]
    APP --> CFG
    CFG --> M1
    CFG -. "Configuration can be changed later" .-> M2
    CFG -. "Configuration can be changed later" .-> M3
```

The PDF's example progression is:

-   **Day 5:** `chat-default` maps to `openai/gpt-4o-mini`.
-   **Day 7:** the same alias can map to a fine-tuned model.
-   **Day 8:** the same alias can map to a self-hosted vLLM deployment.

The application continues to request `chat-default`. The operator
changes the mapping in `config.yaml`. This avoids changing application
code, rebuilding the application image, or deploying a new application
version solely because the underlying model changed.

**Why this matters:** model selection becomes an operational
configuration decision rather than a hard-coded application dependency.
It also makes rollback easier: restore the previous mapping.

---

### 6. LiteLLM `config.yaml`: the four main sections

four sections.

| Section | Responsibility | Example keys |
|---|---|---|
| `model_list` | Defines aliases and the real model deployments behind them | `model_name`, `litellm_params` |
| `router_settings` | Controls retries, timeouts, routing, and fallbacks | `num_retries`, `fallbacks` |
| `litellm_settings` | Controls caching, callbacks, and general LiteLLM behaviour | `cache`, `cache_params` |
| `general_settings` | Controls gateway-wide settings such as the master key and database | `master_key`, `database_url` |

#### 6.1 `model_list`

`model_list` defines which models the gateway exposes. Each entry has a
logical `model_name` and a `litellm_params` section describing the real
provider/model and its connection parameters.

Example:

``` yaml
model_list:
  - model_name: chat-default
    litellm_params:
      model: openai/gpt-4o-mini
      api_key: os.environ/OPENAI_API_KEY

  - model_name: chat-fallback
    litellm_params:
      model: openai/gpt-4o-mini
      api_key: os.environ/OPENAI_API_KEY

  - model_name: embed-default
    litellm_params:
      model: openai/text-embedding-3-small
      api_key: os.environ/OPENAI_API_KEY
```

Interpretation:

-   `chat-default` is the primary chat alias requested by the
    application.
-   `chat-fallback` is a separate alias that can be used if the primary
    alias fails.
-   `embed-default` is the embedding alias used for embedding requests.
-   `model` identifies the provider and actual model deployment.
-   `api_key` tells LiteLLM to read the secret from an environment
    variable.

#### 6.2 `router_settings`

`router_settings` controls how the gateway handles routing and failures.

``` yaml
router_settings:
  num_retries: 2
  timeout: 60
  fallbacks:
    - chat-default: [chat-fallback]
```

In this example:

-   LiteLLM can retry a failed request up to two times according to the
    configured retry behaviour.
-   Each attempt has a timeout of 60 seconds.
-   If `chat-default` cannot serve the request after the retry/failure
    handling, LiteLLM can try `chat-fallback`.

#### 6.3 `litellm_settings`

This section controls general LiteLLM behaviour, including caching.

``` yaml
litellm_settings:
  cache: true
  cache_params:
    type: local
    ttl: 3600
```

This enables caching and uses a local cache with a time-to-live (TTL) of
3,600 seconds.

#### 6.4 `general_settings`

This section contains gateway-wide settings, including the master key
and database connection.

``` yaml
general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
  database_url: os.environ/DATABASE_URL
```

The `master_key` and `database_url` as key settings. The
exact environment-variable names and supported syntax must match the
deployed LiteLLM version and configuration.

#### 6.5 Keep secrets out of YAML

Do not paste real provider keys or master keys into `config.yaml`.
Reference environment variables instead.

Example `.env` file (illustrative; do not commit the real file):

``` dotenv
LITELLM_MASTER_KEY=replace-with-a-strong-secret
OPENAI_API_KEY=replace-with-provider-secret
DATABASE_URL=postgresql://user:password@litellm-db:5432/litellm
```

The configuration can refer to an environment variable:

``` yaml
api_key: os.environ/OPENAI_API_KEY
```

Commit a safe `config.yaml` and an `.env.example` containing placeholder
values. Never commit actual credentials.

---

### 7. Run LiteLLM as a Docker Compose overlay

A **Compose overlay** is an additional Compose file that adds services
or overrides configuration from a base Compose file. In this lab, the
overlay adds:

-   The LiteLLM service, exposed on port `4000`.
-   A PostgreSQL service named `litellm-db`.
-   Environment overrides that point the application to the gateway.

#### 7.1 Start the gateway

``` bash
# The .env file must define LITELLM_MASTER_KEY and OPENAI_API_KEY.
docker compose \
  -f docker-compose.yml \
  -f docker-compose.gateway.yml \
  up -d --build
```

Check the running services:

``` bash
docker compose ps
```

Follow the LiteLLM logs:

``` bash
docker compose logs -f litellm
```

#### 7.2 Application environment in the overlay

``` dotenv
LLM_BASE_URL=http://litellm:4000/v1
LLM_MODEL=chat-default
EMBEDDING_MODEL=embed-default
LLM_API_KEY=${LITELLM_MASTER_KEY}
```

`litellm` is the Compose service name. Within a shared Compose network,
the application can use that service name to reach the gateway. The
application should use the gateway URL rather than the public provider
URL.

For a production deployment, give applications appropriately scoped
virtual keys instead of sharing the administrative master key.

---

### 8. Test the gateway directly

Test the gateway independently before debugging the application. This
separates gateway problems from application configuration problems.

#### 8.1 Check gateway health

``` bash
curl localhost:4000/health/liveliness
```

A successful response indicates that the gateway's liveness endpoint is
responding. Health endpoint names can vary by release.

#### 8.2 List the available model aliases

``` bash
curl localhost:4000/v1/models \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY"
```

This checks whether the gateway exposes the expected aliases, such as
`chat-default` and `embed-default`.

#### 8.3 Send a chat request through an alias

``` bash
curl localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "chat-default",
    "messages": [
      {"role": "user", "content": "Say hi"}
    ]
  }'
```

This request uses the alias `chat-default`, not a provider-specific
model name. LiteLLM resolves the alias and sends the request to the
configured deployment.

#### 8.4 Debug one layer at a time

Use this order:

1.  **Is the gateway up?** Check the health endpoint and container
    status.
2.  **Can the gateway reach the provider?** Check gateway logs, provider
    credentials, network access, and provider availability.
3.  **Can the application reach the gateway?** Check the base URL,
    Compose networking, and gateway key.
4.  **Can the application complete its actual task?** Test the RAG or
    other application workflow after the lower layers work.

If an endpoint fails, verify the documentation for the image version
being used.

---

### 9. Routing: choosing between model deployments

**Routing** is the process of selecting which configured model
deployment receives a request. A single alias can represent multiple
deployments, and the router chooses one based on the configured
strategy.

Four strategies:

| Strategy | How it selects a deployment | Typical use |
|---|---|---|
| `simple-shuffle` | Selects randomly, with optional weighting | Deployments with similar performance and capacity |
| `least-busy` | Selects the deployment with the fewest requests in flight | Deployments with uneven request durations |
| `latency-based-routing` | Selects based on recent response latency | Deployments in different regions or with different response times |
| `usage-based-routing` | Selects based on token usage so far | Staying within per-deployment usage quotas |

#### 9.1 Multiple deployments behind one alias

To create a pool, define multiple entries in `model_list` with the same
`model_name`. The router treats those entries as deployments available
for the same alias.

Example:

``` yaml
model_list:
  - model_name: chat-default
    litellm_params:
      model: openai/gpt-4o-mini
      api_key: os.environ/OPENAI_KEY_A

  - model_name: chat-default
    litellm_params:
      model: openai/gpt-4o-mini
      api_key: os.environ/OPENAI_KEY_B

router_settings:
  routing_strategy: simple-shuffle
```

Both deployments use the alias `chat-default`. The application still
sends requests to `chat-default`; the router distributes those requests
across the configured entries.

#### 9.2 Benefits of multiple deployments

-   **Load distribution:** requests can be spread across keys or
    regions.
-   **Higher combined capacity:** multiple deployments may provide more
    aggregate rate-limit capacity, subject to provider account and
    deployment limits.
-   **Resilience:** one failing deployment does not necessarily make the
    entire alias unavailable if another healthy deployment is available.

The same pattern can be used for a hosted model and a self-hosted vLLM
server, provided both deployments are configured compatibly.

---

### 10. Retries, timeouts, and cooldowns

These settings help the gateway handle transient failures and avoid
repeatedly sending traffic to an unhealthy deployment.

| Setting | Meaning | Operational consideration |
|---|---|---|
| `num_retries` | Number of retry attempts made for a failed call before the request gives up or proceeds through failure handling | Keep retries small; 2 as a typical example |
| `timeout` | Maximum time allowed for an individual attempt before it times out | Choose a timeout that fits the application's user-facing latency requirement |
| `allowed_fails` | Failure threshold used when deciding whether a deployment should be considered unhealthy | Avoid continuing to send requests to a repeatedly failing deployment |
| `cooldown` | Period during which a deployment that has failed repeatedly is paused from receiving traffic | Gives an unhealthy backend time to recover |

#### 10.1 Why retry count and timeout matter

Retries can improve reliability when a failure is temporary. However,
retries also increase total response time.

Example:

-   Timeout per attempt: 60 seconds.
-   Retry count: 2.
-   A request can wait approximately 3 minutes across the initial
    attempt and two retries before fallback handling begins.

``` mermaid
flowchart TD
    R["Request"] --> A1["Attempt 1<br/>up to 60 seconds"]
    A1 -->|Failure| A2["Retry 1<br/>up to 60 seconds"]
    A2 -->|Failure| A3["Retry 2<br/>up to 60 seconds"]
    A3 -->|Still failing| F["Fallback handling"]
    A1 -->|Success| S["Return response"]
    A2 -->|Success| S
    A3 -->|Success| S
```

This is a worst-case illustration, not a guarantee that every request
waits for the full timeout. Actual timing depends on the failure type
and implementation.

**Important distinction:** retries help with brief or transient
failures. They do not make a fully unavailable provider healthy. A
suitable fallback and sensible timeout are still needed.

---

### 11. Fallback: use another deployment after failure

A **fallback** is an alternative model alias or deployment that the
gateway tries when the primary route cannot successfully serve a
request.

The purpose is to prevent a failure in one model deployment from
immediately becoming a failure visible to the application caller.

#### 11.1 Fallback flow

``` mermaid
flowchart LR
    R["Application request<br/>chat-default"] --> P["Primary alias"]
    P -->|Fails| RT["Retry configured times"]
    RT -->|Still fails| FB["Fallback alias<br/>chat-fallback"]
    FB -->|Success| OUT["Return response to caller"]
    P -->|Success| OUT
```

Example configuration:

``` yaml
router_settings:
  num_retries: 2
  fallbacks:
    - chat-default: [chat-fallback]
```

The application asks for `chat-default`. If the primary alias fails
after the configured retry handling, LiteLLM can attempt
`chat-fallback`. If the fallback succeeds, the application receives a
response without needing to select the fallback itself.

#### 11.2 Fallback types described in the PDF

| Fallback configuration | Trigger | Typical fallback target |
|---|---|---|
| `fallbacks` | Errors, outages, or rate limits | Another provider or model |
| `context_window_fallbacks` | The prompt is too long for the selected model | A model with a larger context window |
| `content_policy_fallbacks` | A provider refuses a request on policy grounds | Another model, subject to its own policy and suitability |

A fallback should be tested deliberately. A fallback that has never been
exercised is not proven to work.

#### 11.3 Deliberately test a fallback

We suggest making the primary deployment fail temporarily,
for example by supplying an intentionally incorrect API key or API base
for the primary model entry.

Illustrative configuration:

``` yaml
model_list:
  - model_name: chat-default
    litellm_params:
      model: openai/gpt-4o-mini
      api_key: wrong-on-purpose

  - model_name: chat-fallback
    litellm_params:
      model: openai/gpt-4o-mini
      api_key: os.environ/OPENAI_API_KEY

router_settings:
  num_retries: 2
  fallbacks:
    - chat-default: [chat-fallback]
```

Then:

``` bash
docker compose restart litellm
docker compose logs -f litellm
```

Call `chat-default` and inspect the logs. The expected evidence is that
the primary route fails and is retried, then the fallback route returns
a normal answer.

**Safety note:** use a test environment for deliberate failures. Restore
the correct primary credentials immediately after the test. Never leave
an intentionally broken credential in a production configuration.

---

### 12. Virtual keys: one key per application or team

A **virtual key** is a gateway-issued credential that an application or
user uses to access LiteLLM. It is not the real provider API key.
LiteLLM can associate the virtual key with allowed models, budgets, rate
limits, and metadata.

Two key types:

| Key type | Purpose | Where it should be used |
|---|---|---|
| Master key | Administrative access to the gateway | Admin operations only; never place it in an application |
| Virtual key | Scoped access for an application, team, or user | Application configuration or approved client |

#### 12.1 Generate a virtual key

``` bash
curl -X POST localhost:4000/key/generate \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "models": ["chat-default", "embed-default"],
    "max_budget": 1.0,
    "rpm_limit": 30,
    "metadata": {
      "team": "bootcamp"
    }
  }'
```

This example asks the gateway to generate a key that:

-   Can use `chat-default` and `embed-default`.
-   Has a budget 1 
-   Is limited to 30 requests per minute.
-   Carries metadata identifying the team as `bootcamp`.

Use the returned virtual key in the application. Keep the master key
restricted to administrative operations.

#### 12.2 Why virtual keys matter: blast radius

The **blast radius** is the amount of damage or exposure that can result
when a credential is compromised.

If every application uses a real provider key or a shared administrative
key, one leaked credential can expose a large amount of provider
capacity. If each application uses its own limited virtual key, the
compromised key can be restricted to its permitted models and budget.
The real provider key remains inside the gateway.

``` mermaid
flowchart TD
    ADMIN["Gateway administrator"] --> MASTER["Master key<br/>admin operations only"]
    MASTER --> GW["LiteLLM Gateway"]
    GW --> K1["Virtual key: RAG app<br/>allowed models + budget"]
    GW --> K2["Virtual key: evaluation app<br/>allowed models + budget"]
    GW --> K3["Virtual key: internal tool<br/>allowed models + budget"]
```

---

### 13. Budgets and rate limits

Budgets and rate limits protect the gateway and provider accounts from
uncontrolled usage.

| Control | What it limits | Behaviour when the limit is reached |
|---|---|---|
| `max_budget` | Total spend allowed for a key | Requests are rejected until the budget resets or is increased |
| `budget_duration` | How often the budget resets | Defines the budget period, such as daily or monthly |
| `rpm_limit` | Requests per minute | Excess requests are rejected, typically with HTTP 429 |
| `tpm_limit` | Tokens per minute | Helps protect a shared token-throughput quota |
| `models` | Which model aliases the key may use | Requests for unapproved aliases are refused |

#### 13.1 Example

``` json
{
  "models": ["chat-default", "embed-default"],
  "max_budget": 1.0,
  "rpm_limit": 30,
  "tpm_limit": 10000,
  "metadata": {
    "team": "rag-platform"
  }
}
```

This is an illustrative key configuration. The actual allowed fields and
units must be checked against the LiteLLM version in use.

**Practical lab tip:** start with a deliberately low budget so that the
budget-rejection behaviour is easy to observe. Do not use an
artificially low limit in a production workload without understanding
its effect on users.

---

### 14. Cost tracking: understand who spent what

Cost tracking helps operators understand model usage by key, user, team,
or application.

The process has four stages:

1.  **Count tokens:** collect input-token and output-token usage for
    each model call.
2.  **Price the usage:** use a model pricing table to estimate the cost
    of the call.
3.  **Store the records:** persist key, user, and team usage information
    in PostgreSQL.
4.  **Report the spend:** inspect key information, spend logs, and the
    administration UI.

``` mermaid
flowchart LR
    CALL["Model call"] --> TOK["Input and output<br/>token counts"]
    TOK --> PRICE["Model price table<br/>calculates estimated cost"]
    PRICE --> DB[("PostgreSQL<br/>usage and spend records")]
    DB --> REPORT["Key information,<br/>spend logs and reports"]
```

#### 14.1 Important limitations

-   Gateway cost values are calculated estimates; they are not the
    provider's final invoice. Reconcile them with the provider invoice.
-   Custom or self-hosted models may show zero cost if a price has not
    been configured for them.
-   Add metadata such as `team` and `app` to keys so that usage can be
    grouped meaningfully.

Example metadata:

``` json
{
  "metadata": {
    "team": "platform",
    "app": "internal-rag"
  }
}
```

This metadata makes it easier to answer questions such as:

-   How much estimated model spend came from the RAG application?
-   Which team is consuming the most tokens?
-   Which virtual key is responsible for a usage spike?

---

### 15. Caching: exact cache and semantic cache

**Caching** stores a result so that a repeated request can be served
without making another model call. This can reduce latency and avoid
paying for repeated identical model requests.

Exact caching from semantic caching.

| Aspect | Exact cache | Semantic cache |
|---|---|---|
| Cache hit condition | The request is identical | The meaning of the new request is sufficiently similar to a stored request |
| Required infrastructure | A cache store, such as in-memory storage or Redis | Embeddings and a vector store |
| Main risk | Generally lower for identical inputs, although context and identity still matter | A similar but meaningfully different question may receive an incorrect cached answer |
| Best fit | Repeated identical prompts | Paraphrased repeats and FAQ-style traffic |

#### 15.1 Exact caching

An exact cache checks whether the incoming request matches a previously
cached request. If it matches and the cache entry is still valid, the
gateway can return the cached result instead of calling the model again.

Example:

``` yaml
litellm_settings:
  cache: true
  cache_params:
    type: local
    ttl: 3600
```

`ttl` means **time to live**. In this example, a cache entry is
configured to remain valid for 3,600 seconds (one hour).

Conceptual flow:

``` mermaid
flowchart TD
    Q["Incoming model request"] --> C{"Matching cache entry?"}
    C -->|Yes| HIT["Return cached response"]
    C -->|No| MODEL["Call selected model"]
    MODEL --> SAVE["Store response in cache"]
    SAVE --> OUT["Return model response"]
```

#### 15.2 Semantic caching

A semantic cache compares the meaning of a new request with previously
stored requests. It generally uses embeddings and a vector store to find
semantically similar prompts.

For example:

-   Stored question: "How do I reset my password?"
-   New question: "What is the process for changing my password?"

An exact cache may treat these as different strings. A semantic cache
may consider them similar and retrieve a prior response if the
similarity threshold and application rules allow it.

Semantic caching needs careful threshold selection and validation.
Similar wording does not always mean the user is asking the same
question.

#### 15.3 Caching pitfalls in RAG systems

Caching RAG responses requires particular care because answers depend on
retrieved documents, user permissions, and the current knowledge base.

##### A. Stale answers

If the knowledge base changes, a cached answer may still reflect the old
documents until the cache entry expires.

**Controls:**

- Use an appropriately short TTL for information that changes frequently. 
- Invalidate or clear relevant cache entries after document ingestion or updates. 
- Consider including a knowledge-base or index version in the cache identity when designing a production cache.

##### B. Private data leakage

A response generated using one user's private documents must never be
returned to another user.

**Controls:**

- Do not share cache entries across users or tenants when the response depends on private data.
- Include the correct user, tenant, permission scope, and retrieval context in the cache identity where caching is permitted.
- Avoid caching sensitive or user-specific prompts unless isolation is guaranteed.

##### C. Randomness and generation settings

A model configured with a high temperature can produce different
responses for the same prompt. Caching stores one generated response and
reuses it, which removes that variation for cache hits.

This may be acceptable for factual question answering but undesirable
for creative generation where varied outputs are expected.

**Design rule:** caching is not automatically safe just because two
prompts look identical. The full request context, user identity,
retrieval state, and generation settings can affect whether reuse is
correct.

---

### 16. Run the gateway responsibly

The gateway is a critical shared dependency. If it becomes unavailable,
applications that rely on it may lose access to every configured model.

Four operational responsibilities:

#### 16.1 Plan for gateway availability

If the gateway is down, all model calls routed through it can fail. Plan
health checks and replicas as the deployment evolves.

#### 16.2 Keep the gateway private

Do not expose the gateway publicly without authentication and TLS. Only
the applications and administrators that need access should be able to
reach it.

#### 16.3 Treat logs as sensitive

Request logs and spend logs may contain user prompts, document excerpts,
or other sensitive information. Decide:

-   Which request fields should be logged.
-   Whether prompt and response content should be excluded or redacted.
-   Who can read the logs.
-   How long logs should be retained.

#### 16.4 Rotate and revoke keys

Rotate the master key and provider keys according to the organisation's
secret-management process. Revoke virtual keys that are no longer
needed.

Operational checklist:

-   [ ] Gateway is not publicly exposed without authentication and TLS.
-   [ ] Only required application services can reach the gateway.
-   [ ] Master key is restricted to administrative use.
-   [ ] Applications use scoped virtual keys.
-   [ ] Provider keys are stored as secrets or environment variables.
-   [ ] Prompt and response logging follows data-handling requirements.
-   [ ] Key rotation and virtual-key revocation procedures exist.
-   [ ] Health checks and recovery plans are defined.
-   [ ] Gateway availability is monitored because it is a shared
    dependency.

---

### 17. Troubleshooting common gateway errors

Troubleshooting table:

| Symptom | Likely cause | What to check |
|---|---|---|
| `401 Unauthorized` | Missing or incorrect key in the `Authorization` header | `LLM_API_KEY` and the gateway master/virtual key |
| Model not found | Requested alias is not present in `model_list` | Run `curl /v1/models` and check `config.yaml` |
| Connection refused | Incorrect host, another container using `localhost`, or gateway not ready | `docker compose ps`, service hostname, and logs |
| `429 Too Many Requests` | The key's `rpm_limit` or provider rate limit has been reached | Key limits and provider quota |
| Budget exceeded | The key has reached `max_budget` | Key information and budget configuration |
| Gateway exits during startup | Database is not ready or `DATABASE_URL` is invalid | `docker compose logs litellm` and database configuration |

#### 17.1 A disciplined troubleshooting order

``` mermaid
flowchart TD
    A["Check gateway process and health"] --> B["Check provider connectivity and credentials"]
    B --> C["Check application-to-gateway URL and key"]
    C --> D["Check model alias and application request"]
    D --> E["Test the complete RAG/application workflow"]
```

Do not start by changing the RAG application's prompt or retrieval logic
if the gateway itself is unreachable. Verify each infrastructure layer
in sequence.

---

### 18. Day 5 lab: fallback, caching, and cost tracking

The lab connects the concepts into one working gateway.

#### Step 1 --- Start the gateway

Start the Docker Compose overlay and check that the gateway is healthy.

``` bash
docker compose \
  -f docker-compose.yml \
  -f docker-compose.gateway.yml \
  up -d --build

docker compose ps
docker compose logs -f litellm
```

Then test the model list:

``` bash
curl localhost:4000/v1/models \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY"
```

#### Step 2 --- Point the application to LiteLLM

Set the application environment to use the gateway:

``` dotenv
LLM_BASE_URL=http://litellm:4000/v1
LLM_MODEL=chat-default
EMBEDDING_MODEL=embed-default
LLM_API_KEY=${LITELLM_MASTER_KEY}
```

For a production-style setup, use a virtual key scoped to the
application instead of the master key.

Ask a question through the RAG application and verify that it receives
an answer.

#### Step 3 --- Generate a virtual key

Create a key with a small budget and a request limit.

``` bash
curl -X POST localhost:4000/key/generate \
  -H "Authorization: Bearer $LITELLM_MASTER_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "models": ["chat-default", "embed-default"],
    "max_budget": 1.0,
    "rpm_limit": 30,
    "metadata": {"team": "bootcamp"}
  }'
```

Record the returned key securely and configure the application to use
it.

#### Step 4 --- Prove fallback works

Temporarily make the primary deployment fail in a controlled lab
environment. Use deliberately incorrect primary API
key or API base, restarting LiteLLM, and making a request to the primary
alias.

``` bash
docker compose restart litellm
docker compose logs -f litellm
```

Expected evidence:

-   The primary deployment reports an error.
-   Retry handling is visible in the logs.
-   LiteLLM attempts the configured fallback.
-   The fallback returns a normal answer.

Restore the correct primary configuration after the test.

#### Step 5 --- Prove caching works

Send the same request twice.

Record the latency for both calls:

| Request | Expected behaviour |
|---|---|
| First identical request | Cache miss; model is called; result is stored |
| Second identical request | Cache hit; stored result is returned more quickly |

The exact latency improvement depends on the model, network, and cache
implementation. The important evidence is that the repeated request is
served from the cache.

#### Step 6 --- Inspect spend

Inspect the virtual key's usage and spend information in the gateway.
Confirm that usage is associated with the correct key and metadata.

#### 18.1 Lab evidence checklist

-   [ ] Gateway is healthy.
-   [ ] Gateway lists the configured aliases.
-   [ ] RAG application answers through the gateway.
-   [ ] A virtual key with a budget and rate limit works.
-   [ ] A forced primary failure is served by the fallback.
-   [ ] Logs show the primary failure, retries, and fallback.
-   [ ] The second identical request is faster or otherwise evidenced as
    a cache hit.
-   [ ] The key's spend/usage information can be inspected.

Keep the following evidence:

-   `config.yaml` with explanatory comments.
-   Logs showing fallback behaviour.
-   First-request and second-request latency measurements.
-   Virtual-key spend output.

**Never commit real keys.** Commit `config.yaml` and a placeholder-only
`.env.example`, not the real `.env` file.

---

### 19. Quick knowledge check

Try to answer these without looking at the explanations.

#### Q1. Why does the application request `chat-default` instead of a provider model name?

**Answer:** `chat-default` is a stable model alias. LiteLLM maps it to
the actual provider/model deployment. The operator can change the
underlying model in gateway configuration without changing application
code.

#### Q2. What is the difference between a master key and a virtual key?

**Answer:** The master key is an administrative credential for gateway
management and must not be placed in an application. A virtual key is a
scoped credential issued to an application, team, or user and can have
allowed models, budgets, rate limits, and metadata.

#### Q3. When does a fallback take over?

**Answer:** A fallback is attempted when the primary route cannot serve
the request and the configured retry/failure handling has been
exhausted, subject to the gateway's fallback configuration and the type
of failure.

#### Q4. Name one risk of caching RAG answers.

**Answer:** A cached answer can become stale after the knowledge base
changes. Another important risk is returning one user's private-document
answer to another user if cache entries are not isolated by identity and
permissions.

#### Q5. What happens if two `model_list` entries share the same `model_name`?

**Answer:** They are treated as multiple deployments behind the same
alias. The router can distribute requests across those deployments
according to its routing strategy.

---

### 20. Key takeaways

1.  **One doorway for every model:** a gateway provides a common
    OpenAI-compatible API so applications do not need to integrate
    directly with every provider.
2.  **Ask for roles, not vendors:** aliases such as `chat-default`
    separate application code from the actual model deployment.
3.  **Plan for failure:** retries, timeouts, cooldowns, and tested
    fallbacks help the system handle provider failures.
4.  **Give every application its own key:** scoped virtual keys with
    budgets and rate limits reduce the impact of a leaked credential and
    make usage attributable.
5.  **Track spend:** token counts and model pricing estimates provide
    visibility by key, user, team, or application; reconcile estimates
    with provider invoices.
6.  **Cache with care:** exact caching can reduce repeated cost and
    latency, but RAG caching must account for stale documents, user
    privacy, permissions, and generation randomness.
7.  **Protect the gateway:** keep it private, secure it with
    authentication and TLS, manage secrets carefully, and treat logs as
    potentially sensitive.

---

### 21. Before Day 6

The PDF's wrap-up asks learners to:

-   Finish the Day 5 lab and keep the gateway running.
-   Commit `config.yaml` and `.env.example`, but never commit real keys.
-   Record evidence of fallback and caching behaviour.
-   Install the MLflow Python package in preparation for Day 6:

``` bash
pip install mlflow
```

#### Day 6 preview: MLflow

The next module covers **experiment tracking and model registry with MLflow**, including:

-   Tracking runs, parameters, metrics, and artifacts.
-   Comparing prompt and model experiments.
-   Registering and versioning a model.

The next lab is to track and compare prompt and model experiments in
MLflow.

---

### 22. Glossary

| Term | Meaning |
|---|---|
| Model gateway | A central service that applications use to access multiple model providers or deployments through a common interface. |
| LiteLLM Proxy | The standalone LiteLLM gateway server used to centralize model access and operational controls. |
| Provider | The service or infrastructure that hosts and serves a model, such as a hosted API provider or a local inference server. |
| Deployment | A configured instance or endpoint of a model that can receive inference requests. |
| Model alias | A stable logical name, such as `chat-default`, mapped by the gateway to one or more actual model deployments. |
| Routing | Selecting a deployment to handle a request. |
| Retry | Repeating a failed request attempt according to configured rules. |
| Timeout | The maximum time allowed for an operation or attempt before it is stopped. |
| Fallback | An alternative model route used when the primary route cannot serve a request. |
| Master key | An administrative gateway credential. |
| Virtual key | A gateway-issued credential scoped to an application, user, or team. |
| Budget | A maximum permitted spend associated with a key or other configured scope. |
| RPM | Requests per minute. |
| TPM | Tokens per minute. |
| Cost tracking | Recording token usage and estimating spend for model calls. |
| Exact cache | A cache that reuses a response for an identical request. |
| Semantic cache | A cache that may reuse a response when a new request is sufficiently similar in meaning to a stored request. |
| TTL | Time to live; the duration for which a cache entry remains valid. |
| Blast radius | The scope of damage or exposure if a credential or component is compromised. |
| Compose overlay | An additional Docker Compose file that extends or overrides a base Compose configuration. |
| OpenAI-compatible API | An API interface that follows the OpenAI request/response conventions, allowing compatible clients to call another service by changing configuration. |

## MLflow --- Reproducible Experiments and Versioned Models

### 1. Introduction to [MLflow](https://mlflow.org/)

#### 1.1 What is MLflow?

MLflow is an open-source platform used to manage the machine-learning
lifecycle. In this module, the main focus is **experiment tracking** and
the **Model Registry**.

For an LLM application, MLflow helps record exactly how an experiment
was configured, what results it produced, which files were used, and
which model or configuration was eventually selected for deployment.

For example, imagine that a Retrieval-Augmented Generation (RAG)
application is producing poor answers. You experiment with:

-   Different prompt versions.
-   Different chunk sizes.
-   Different retrieval values such as `top_k`.
-   Different embedding models.
-   Different LLM gateway aliases and sampling settings.

Without experiment tracking, it is difficult to know which combination
produced the best result or to reproduce that result later. MLflow gives
the team a central place to record and compare these experiments.

**Core idea:** MLflow helps answer, *"Which change improved the result,
and can we prove and reproduce it?"*

#### 1.2 Why experiment tracking is needed

Without a tracking system, teams commonly face the following problems:

1.  **Configuration is forgotten:** An experiment may work well, but
    nobody remembers the exact prompt, chunk size, model, or other
    settings.
2.  **Results are maintained manually:** Scores copied into spreadsheets
    become outdated and are difficult to audit.
3.  **Results cannot be reproduced:** A teammate may rerun the same
    notebook but obtain different results because the original
    configuration, data, or dependencies were not recorded.
4.  **Work is isolated:** Experiments may exist only on one developer's
    laptop or in a notebook.
5.  **Model versions are unclear:** The team may not know which model or
    configuration is currently serving production traffic.
6.  **Rollback is difficult:** If a new version performs poorly, the
    team may not know which previous version was good or how to restore
    it.

MLflow addresses these problems through a central tracking server,
experiment/run records, artifact storage, and a Model Registry.

#### 1.3 MLflow and an LLM gateway solve different problems

An LLM gateway and MLflow complement one another, but they have
different responsibilities.

  -----------------------------------------------------------------------
  LLM gateway                         MLflow
  ----------------------------------- -----------------------------------
  Provides a common API for accessing Records experiments and their
  models.                             outcomes.

  Can manage model aliases, retries,  Records which model alias and
  and fallbacks.                      settings an experiment used.

  Can track request usage, budgets,   Helps determine what changed and
  and cost.                           how that change affected quality,
                                      latency, or cost.

  Handles model-call routing.         Handles experiment comparison and
                                      model/configuration versioning.
  -----------------------------------------------------------------------

For example, the gateway may tell you how much a request to
`chat-default` cost. MLflow can help determine whether changing the
prompt or retrieval configuration while using that alias improved the
evaluation results.

#### 1.4 Main capabilities covered in this module

  -----------------------------------------------------------------------
  Capability                          Purpose
  ----------------------------------- -----------------------------------
  Tracking                            Record experiments, runs,
                                      parameters, metrics, tags, and
                                      artifacts.

  Comparing                           Compare runs to identify promising
                                      configurations.

  Artifact management                 Store prompts, configuration files,
                                      plots, and model files.

  Model Registry                      Maintain named models and numbered
                                      versions linked to their
                                      originating runs.

  Aliases and rollback                Point an application to a chosen
                                      version and move the alias when
                                      promoting or rolling back.
  -----------------------------------------------------------------------

MLflow is open source and can be self-hosted. Self-hosting allows the
team to operate the tracking service within its own environment, subject
to appropriate access controls and security configuration.

### 2. MLflow Architecture

#### 2.1 High-level architecture

An MLflow deployment commonly has a tracking server, a backend store,
and an artifact store.

``` mermaid
flowchart LR
    A[Scripts and notebooks] --> S[MLflow Tracking Server]
    B[Evaluation jobs] --> S
    C[CI pipeline] --> S

    S --> T[Tracking API]
    S --> U[Web UI]
    S --> R[Model Registry]

    S --> DB[(Backend store<br/>Parameters, metrics, tags,<br/>run metadata and registry data)]
    S --> AS[(Artifact store<br/>Prompts, configs, plots,<br/>models and other files)]

    U --> H[Developer compares runs]
    R --> APP[Applications and pipelines]
    APP -->|Load model by alias| R
```

**How the components work together:**

1.  A training script, notebook, evaluation job, or CI pipeline sends
    tracking information to the MLflow Tracking Server.
2.  The Tracking API accepts run information such as parameters,
    metrics, tags, and artifact uploads.
3.  The backend store persists structured metadata.
4.  The artifact store holds files and model artifacts.
5.  The Web UI lets developers inspect experiments, runs, metrics, and
    artifacts.
6.  The Model Registry manages named models, versions, and aliases.
7.  Applications can load a registered model through a registry URI,
    often using an alias rather than hard-coding a version number.

#### 2.2 MLflow Tracking Server

The **Tracking Server** is the central service to which MLflow clients
send experiment information.

It provides:

-   A Tracking API for logging and retrieving experiment information.
-   A Web UI for inspecting and comparing runs.
-   Model Registry functionality for registering and managing model
    versions.

A central server is useful when multiple developers, scripts, and CI
jobs need to write to and inspect the same tracking system.

#### 2.3 Backend store

The **backend store** stores structured metadata about experiments and
runs.

Typical information includes:

-   Experiment and run metadata.
-   Parameters.
-   Metrics.
-   Tags.
-   Model Registry metadata and version information.

This information is relatively small and structured, so it belongs in a
database.

Examples used in the bootcamp:

-   SQLite for a local lab or small setup.
-   PostgreSQL or MySQL for a production-oriented setup.

#### 2.4 Artifact store

The **artifact store** stores files generated or used by an experiment.

Examples include:

-   Prompt files.
-   `config.yaml` files.
-   Evaluation reports and plots.
-   Dependency files such as `requirements.txt`.
-   Model files and packaged model artifacts.

Artifacts are file-like and may be much larger than run metadata. They
are therefore stored in a filesystem or object-storage service rather
than being treated as ordinary parameter/metric records.

Examples include:

-   A local directory.
-   A directory mounted into a Docker volume.
-   Amazon S3, Google Cloud Storage, or Azure Blob Storage.

#### 2.5 Backend store versus artifact store

  -----------------------------------------------------------------------
  Aspect                  Backend store           Artifact store
  ----------------------- ----------------------- -----------------------
  Stores                  Structured run metadata Files and directories

  Examples                Parameters, metrics,    Prompts, configs,
                          tags, registry metadata plots, models

  Typical technology      SQLite, PostgreSQL,     Local filesystem, S3,
                          MySQL                   GCS, Azure Blob

  Data shape              Small and structured    File-like and often
                                                  larger

  Main purpose            Search, filter, and     Preserve the files
                          inspect runs            needed to inspect or
                                                  reproduce a run
  -----------------------------------------------------------------------

**Interview point:** MLflow does not normally store every prompt file or
model binary as a parameter in the backend database. It stores
structured metadata in the backend store and file-based artifacts in the
artifact store.

#### 2.6 Local, lab, and production storage setups

  -----------------------------------------------------------------------
  Setup             Backend store     Artifact store    Suitable for
  ----------------- ----------------- ----------------- -----------------
  Quick local setup Local tracking    Local folder      Individual
                    files                               experimentation

  Bootcamp lab      SQLite file in a  Folder in a       Learning and
                    Docker volume     Docker volume     small teams

  Production        PostgreSQL or     S3, GCS, or Azure Teams, shared
                    MySQL             Blob              access, and
                                                        backups
  -----------------------------------------------------------------------

The exact production architecture depends on the MLflow version,
deployment model, security requirements, and storage configuration.

### 3. Running the MLflow Tracking Server

#### 3.1 Docker Compose configuration

The bootcamp starts MLflow using Docker Compose. The following is the
configuration pattern shown in the material:

``` yaml
services:
  mlflow:
    image: ghcr.io/mlflow/mlflow:latest
    command: >
      mlflow server --host 0.0.0.0 --port 5000
      --backend-store-uri sqlite:////mlflow/mlflow.db
      --default-artifact-root /mlflow/artifacts
    ports:
      - "5000:5000"
    volumes:
      - mlflow_data:/mlflow

volumes:
  mlflow_data:
```

**What the important settings mean:**

-   `image`: The container image used to run the MLflow server.
-   `mlflow server`: Starts the MLflow tracking service.
-   `--host 0.0.0.0`: Makes the server listen on all network interfaces
    inside the container.
-   `--port 5000`: Runs the service on port `5000` inside the container.
-   `--backend-store-uri`: Specifies where structured tracking metadata
    is stored. Here it is a SQLite database at `/mlflow/mlflow.db`.
-   `--default-artifact-root`: Specifies the default location for run
    artifacts.
-   `ports`: Maps host port `5000` to container port `5000`.
-   `volumes`: Persists MLflow data beyond the lifecycle of an
    individual container.

For an actual deployment, pin a tested MLflow image version rather than
relying on the mutable `latest` tag. Also configure access control and
artifact serving/storage appropriately.

#### 3.2 Start the server

``` bash
docker compose \
  -f mlflow/docker-compose.mlflow.yml \
  up -d
```

Check that the container is running:

``` bash
docker container ls
```

Set the tracking URI in the terminal where the experiment script will
run:

``` bash
export MLFLOW_TRACKING_URI=http://localhost:5000
```

Open the Web UI:

``` text
http://localhost:5000
```

On Windows PowerShell, the environment-variable syntax is different:

``` powershell
$env:MLFLOW_TRACKING_URI = "http://localhost:5000"
```

#### 3.3 Why `MLFLOW_TRACKING_URI` matters

The tracking URI tells the MLflow client which tracking server should
receive the run information.

If it is not set, MLflow may use a local tracking location such as an
`mlruns` directory, depending on the client configuration and MLflow
version. In that situation, the run may not appear in the server UI
because it was recorded somewhere else.

Check the value:

``` bash
echo $MLFLOW_TRACKING_URI
```

### 4. MLflow UI and Tracking Vocabulary

#### 4.1 Experiments

An **experiment** is a named group of related runs that investigate a
particular question.

For example:

``` text
Experiment: llmops-rag-prompt-retrieval
```

This experiment might investigate how prompt versions, chunk sizes, and
retrieval settings affect RAG answer quality.

Use one experiment to group runs that belong to the same investigation.
The experiment name should describe the question or task being studied.

#### 4.2 Runs

A **run** is one execution or attempt within an experiment. It records
one configuration and the results produced by that configuration.

For example:

``` text
Run: topk4-chunk500
```

This run might use:

``` text
top_k = 4
chunk_size = 500
prompt_version = v2
```

A run records the information needed to understand what was tested and
what happened.

#### 4.3 The four main types of run information

Every run can contain parameters, metrics, tags, and artifacts.

  -------------------------------------------------------------------------
  Type                    Meaning                 Example
  ----------------------- ----------------------- -------------------------
  Parameter               An input setting chosen `top_k = 4`
                          before or during the    
                          run                     

  Metric                  A measured numeric      `keyword_recall = 0.74`
                          result                  

  Tag                     A searchable label or   `git_sha = 3fa9c1e`
                          descriptive metadata    

  Artifact                A file or directory     `prompts/`, `config.yaml`
                          associated with the run 
  -------------------------------------------------------------------------

**Rule of thumb:**

-   If you chose it as an input, log it as a **parameter**.
-   If you measured it as a result, log it as a **metric**.
-   If it is a label used to identify or filter a run, log it as a
    **tag**.
-   If it is a file or directory, log it as an **artifact**.

Do not log a measured result as a parameter. Metrics can be charted and
compared as numerical results; parameters describe the settings used.

#### 4.4 Parameters

Parameters represent the configuration used for a run.

Examples:

``` python
top_k = 4
chunk_size = 500
prompt_version = "v2"
temperature = 0.2
```

Parameters are generally logged once for a run. MLflow stores parameter
values as text in its tracking metadata, even when the original values
are numeric or boolean.

#### 4.5 Metrics

Metrics represent numerical measurements produced by a run.

Examples:

``` python
keyword_recall = 0.74
retrieval_hit_rate = 0.82
latency_ms = 850
```

Metrics are used to evaluate and compare experiment outcomes. A metric
can be logged repeatedly with a step value to record a sequence, such as
training or evaluation progress over time.

#### 4.6 Tags

Tags are labels or descriptive metadata associated with an experiment or
run. They help users identify, search, and filter runs.

Examples:

``` text
git_sha = 3fa9c1e
team = platform-ai
purpose = prompt-evaluation
```

Tags can be edited later, unlike the usual one-time nature of run
parameters.

#### 4.7 Artifacts

Artifacts are files or directories associated with a run.

Example artifact structure:

``` text
run-artifacts/
├── prompts/
│   ├── system_prompt.txt
│   └── answer_prompt.txt
├── config.yaml
├── requirements.txt
└── evaluation_report.json
```

Artifacts preserve important inputs and outputs in file form. They are
particularly important for reproducing LLM experiments because a prompt
or configuration file can change the behaviour of an application.

#### 4.8 Navigating the MLflow UI

The bootcamp introduces four main UI areas:

1.  **Experiments list:** Shows the experiments. Select an experiment to
    inspect its runs.
2.  **Runs table:** Displays one row per run. You can add parameter and
    metric columns, sort by metrics, and filter by parameters or tags.
3.  **Run page:** Shows the selected run's parameters, metrics, tags,
    and Artifacts tab.
4.  **Compare view:** Lets you select multiple runs and compare them.
    Parallel-coordinate and scatter plots can help show how settings
    relate to metric changes.

### 5. Using the MLflow Tracking API

#### 5.1 The basic four-call workflow

The basic tracking workflow uses four key operations:

1.  `mlflow.set_tracking_uri()` --- choose the tracking server.
2.  `mlflow.set_experiment()` --- choose the experiment.
3.  `mlflow.start_run()` --- begin a run.
4.  Logging methods --- record parameters, metrics, tags, and artifacts.

Example from the bootcamp:

``` python
import mlflow

# 1. Tell the client where the tracking server is.
mlflow.set_tracking_uri("http://localhost:5000")

# 2. Choose the experiment that will contain this run.
mlflow.set_experiment("hello-mlflow")

# 3. Start a run and automatically end it when the block exits.
with mlflow.start_run(run_name="first-run"):
    # 4. Record the configuration.
    mlflow.log_param("top_k", 4)

    # Record a measured result.
    mlflow.log_metric("hit_rate", 0.82)

    # Record a text artifact.
    mlflow.log_text(
        "You are a helpful assistant.",
        "prompt.txt"
    )
```

The values above are illustrative examples. Run the code and refresh the
MLflow UI to inspect the experiment and run.

#### 5.2 Understanding the `with mlflow.start_run()` block

`mlflow.start_run()` opens a run. Using it as a Python context manager
ensures that the run is ended when execution leaves the block, including
when an exception occurs.

``` python
with mlflow.start_run(run_name="experiment-1"):
    mlflow.log_param("top_k", 4)
    mlflow.log_metric("recall", 0.74)
```

All logging calls inside the block are associated with the active run.

#### 5.3 Logging multiple parameters and metrics

For a configuration containing several values, use `log_params()` and
`log_metrics()`.

``` python
with mlflow.start_run(run_name="topk4-chunk500"):
    mlflow.log_params({
        "top_k": 4,
        "chunk_size": 500,
        "prompt_version": "v2"
    })

    mlflow.log_metrics({
        "keyword_recall": 0.74,
        "retrieval_hit_rate": 0.82,
        "latency_ms": 850
    })

    mlflow.set_tag("git_sha", "3fa9c1e")
```

This records the input configuration, measured results, and a searchable
Git identifier.

#### 5.4 Logging artifacts

Use artifact logging methods to upload files or directories associated
with a run.

``` python
with mlflow.start_run(run_name="topk4-chunk500"):
    mlflow.log_artifacts(
        "prompts",
        artifact_path="prompts"
    )
```

Here:

-   `prompts` is the local directory being logged.
-   `artifact_path="prompts"` places the uploaded directory under the
    `prompts` path in the run's artifact area.

A single text value can also be logged directly as a text artifact:

``` python
mlflow.log_text(
    "You are a helpful assistant.",
    "prompt.txt"
)
```

#### 5.5 Logging habits for reliable experiments

Follow these practices:

1.  Create one run for each configuration being evaluated.
2.  Give each run a clear, descriptive name.
3.  Log the Git commit identifier, such as `git_sha`.
4.  Use metric steps when recording a metric over a sequence of
    iterations.
5.  Use nested runs when grouping a sweep or related sub-experiments.
6.  Use automatic logging when it is appropriate, but review what is
    being recorded. The bootcamp uses explicit logging so the team
    controls which information is captured.

### 6. What to Track in an LLM Application

#### 6.1 LLM experiment tracking checklist

A useful LLM experiment record should capture more than just the model
name and final score.

  -----------------------------------------------------------------------
  Area                    What to record          Examples
  ----------------------- ----------------------- -----------------------
  Prompt                  Prompt version and      `prompt_version=v2`,
                          prompt files            `prompts/`

  Model                   Gateway alias and       `chat-default`,
                          sampling settings       `temperature`

  Retrieval               Chunking settings,      `chunk_size`, `top_k`
                          `top_k`, embedding      
                          model                   

  Data                    Evaluation-set and      `eval_set=v1`
                          document versions       

  Code                    Git commit and          `git_sha`,
                          dependency versions     `requirements.txt`

  Results                 Quality, speed, and     `keyword_recall`,
                          cost measurements       `latency_ms`, cost
  -----------------------------------------------------------------------

#### 6.2 Why log the gateway alias?

Suppose an application requests the model through the gateway alias:

``` text
chat-default
```

The alias may be configured to point to a particular provider model
today and a different model later. Logging only a vendor or model name
may not accurately describe what the application requested at experiment
time.

Record the alias used by the application, along with any additional
model identity information available and relevant to the experiment.

This makes it easier to connect the experiment record to the
configuration that the application actually used.

#### 6.3 Example: complete RAG run record

For a RAG evaluation, a run could record:

``` python
with mlflow.start_run(run_name="rag-topk4-chunk500-v2"):
    # Input configuration
    mlflow.log_params({
        "top_k": 4,
        "chunk_size": 500,
        "prompt_version": "v2",
        "embedding_model": "embedding-model-name",
        "gateway_alias": "chat-default",
        "temperature": 0.2,
        "eval_set": "rag-eval-v1"
    })

    # Results measured by the evaluation job
    mlflow.log_metrics({
        "retrieval_hit_rate": 0.82,
        "keyword_recall": 0.74,
        "latency_ms": 850,
        "cost_per_request": 0.003
    })

    # Run identification
    mlflow.set_tags({
        "git_sha": "3fa9c1e",
        "purpose": "rag-retrieval-evaluation"
    })

    # Preserve the files needed to understand the run
    mlflow.log_artifacts("prompts", artifact_path="prompts")
    mlflow.log_artifact("config.yaml")
    mlflow.log_artifact("requirements.txt")
```

The metric names and values here are examples. In a real evaluation,
define each metric precisely and ensure that all compared runs use the
same measurement method.

### 7. Evaluating and Comparing Experiments

#### 7.1 Example RAG evaluation metrics

The bootcamp discusses two example quality metrics.

**Retrieval hit rate**

Retrieval hit rate is the share of evaluation questions for which the
expected source document was retrieved.

$$
\text{Retrieval Hit Rate} =
\frac{\text{Questions where expected source was retrieved}}
{\text{Total evaluation questions}}
$$

For example, if the expected source document is retrieved for 82 out of
100 questions:

$$
\text{Retrieval Hit Rate} = \frac{82}{100} = 0.82 = 82\%
$$

**Keyword recall**

Keyword recall measures the average share of expected keywords found in
the generated answer.

A simplified per-answer calculation is:

$$
\text{Keyword Recall} =
\frac{\text{Expected Keywords Found}}
{\text{Total Expected Keywords}}
$$

For example, if an answer contains 8 of 10 expected keywords, its
keyword recall is `0.80`. An evaluation system may average this value
across the full evaluation set.

#### 7.2 Combining metrics to select a candidate

The bootcamp's teaching example uses a simple score:

``` python
score = retrieval_hit_rate + keyword_recall
```

A script can use this score to identify a candidate run.

However, this is only a simplified lab selection method. Adding metrics
assumes that the metrics are suitable to combine and have compatible
interpretations. In a real system, define a deliberate selection rule,
consider metric scales and trade-offs, and include latency, cost, and
other quality or safety requirements where relevant.

#### 7.3 Why a small evaluation set can mislead

A small evaluation set produces noisy measurements. A small difference
between two runs may be caused by evaluation variability rather than a
genuine improvement.

For example, a difference of `0.02` across only 20 questions is not
automatically meaningful.

To reduce the risk of choosing a false winner:

-   Keep the evaluation set fixed when comparing configurations.
-   Review more than one metric.
-   Rerun the strongest candidates before promoting one.
-   Investigate whether the improvement is consistent across questions.
-   Include latency and cost, not just answer quality.

The bootcamp's lab uses fake models to make results deterministic and
demonstrate the workflow. Those results demonstrate experiment tracking;
they should not be interpreted as evidence of real model-answer quality.

#### 7.4 A disciplined run-comparison workflow

``` mermaid
flowchart TD
    A[Create experiment] --> B[Run each configuration]
    B --> C[Log params, metrics, tags and artifacts]
    C --> D[Sort runs by primary metric]
    D --> E[Filter to comparable configurations]
    E --> F[Compare selected runs]
    F --> G[Review quality, latency and cost]
    G --> H[Select a promising candidate]
    H --> I[Rerun candidate on fixed evaluation set]
    I --> J{Passes acceptance criteria?}
    J -- No --> B
    J -- Yes --> K[Register candidate]
```

#### 7.5 How to compare runs in the UI

1.  Open the relevant experiment.
2.  Inspect the runs table.
3.  Add useful parameter and metric columns.
4.  Sort by the primary metric.
5.  Filter runs to hold selected parameters constant.
6.  Select multiple runs and open the Compare view.
7.  Inspect parallel-coordinate and scatter plots.
8.  Review other metrics such as latency and cost.
9.  Rerun the selected candidate before treating it as the winner.

#### 7.6 Common experiment-comparison mistakes

  -----------------------------------------------------------------------
  Mistake                 Why it is a problem     Better approach
  ----------------------- ----------------------- -----------------------
  Selecting the top row   A small score           Rerun promising
  without checking noise  difference may not be   candidates and inspect
                          reliable.               question-level
                                                  behaviour.

  Changing several        You cannot tell which   Change one factor at a
  settings at once        change caused the       time when isolating its
                          result.                 effect.

  Repeatedly tuning to    The configuration may   Keep a separate
  one evaluation set      overfit to that set.    evaluation strategy and
                                                  periodically use unseen
                                                  data.

  Comparing only quality  A higher score may come Evaluate quality,
                          with unacceptable       latency, and cost
                          latency or cost.        together.

  Using different         Results are not         Keep the evaluation set
  evaluation data between directly comparable.    and evaluation
  runs                                            procedure fixed.
  -----------------------------------------------------------------------

### 8. MLflow Model Registry

#### 8.1 What is the Model Registry?

The **Model Registry** is the MLflow component used to manage named
models and their versions.

It helps answer operational questions such as:

-   Which version is currently live?
-   Which experiment run produced this version?
-   Which code and configuration were used?
-   Who promoted the version and when?
-   How can the application return to a previous version?

A registered model has a name and can have multiple numbered versions.
Each version can be associated with the run that produced it.

#### 8.2 Registered model, version, and alias

  -----------------------------------------------------------------------
  Concept                 Meaning                 Example
  ----------------------- ----------------------- -----------------------
  Registered model        The named model entry   `llmops-rag-config`
                          in the registry         

  Model version           A numbered version of   Version `1`, `2`, or
                          that registered model   `3`

  Alias                   A movable name that     `champion`,
                          points to a particular  `challenger`
                          version                 
  -----------------------------------------------------------------------

Example:

``` text
Registered model: llmops-rag-config

Version 1  <- run: topk2-chunk300
Version 2  <- run: topk4-chunk500
Version 3  <- run: topk6-chunk500

Aliases:
champion   -> Version 2
challenger -> Version 3
```

The version number identifies a specific registered version. The alias
identifies a role that can be moved from one version to another.

#### 8.3 Aliases versus older model stages

Older MLflow workflows used fixed model stages such as:

-   `Staging`
-   `Production`

The bootcamp explains that recent MLflow versions deprecate this
fixed-stage approach in favour of aliases that users define and move
themselves.

Examples:

-   `champion` --- the version currently selected as the primary
    candidate or production version.
-   `challenger` --- a version being tested against the current
    champion.

An alias is not itself a model version. It is a reference that points to
a version.

### 9. Registering a Model

#### 9.1 Register a model while logging it

The bootcamp demonstrates packaging a RAG configuration as a PyFunc
model and registering it:

``` python
mlflow.pyfunc.log_model(
    artifact_path="rag_config",
    python_model=RagConfigModel(),
    registered_model_name="llmops-rag-config"
)
```

Conceptually:

1.  `RagConfigModel()` provides the Python model implementation.
2.  `mlflow.pyfunc.log_model()` logs the model in MLflow's PyFunc
    format.
3.  `registered_model_name` associates the logged model with a named
    registry entry.
4.  MLflow creates a new model version for that registered model.

The bootcamp uses a RAG configuration wrapped as a PyFunc model. In a
later fine-tuning workflow, the registered artifact could instead
represent a fine-tuned adapter.

#### 9.2 Register an already logged model

A model artifact from an existing run can also be registered:

``` python
mlflow.register_model(
    "runs:/<run_id>/rag_config",
    "llmops-rag-config"
)
```

Replace `<run_id>` with the actual run ID and ensure that the artifact
path exists in that run.

#### 9.3 Set an alias

Use `MlflowClient` to point an alias at a particular version:

``` python
from mlflow import MlflowClient

client = MlflowClient()

client.set_registered_model_alias(
    "llmops-rag-config",
    "champion",
    2
)
```

This example points the `champion` alias to version `2`.

Each registration of a new version creates the next version number for
that registered model.

#### 9.4 MLflow API version considerations

The bootcamp notes that its example uses `artifact_path` and that, in
MLflow 3, `artifact_path` is deprecated in favour of the newer `name`
argument for the relevant model-logging API.

MLflow APIs evolve. Check the documentation for the version installed in
your environment before copying model-logging code into a production
project. The tracking and registry concepts remain the important ideas.

### 10. Loading Models by Alias

#### 10.1 Load using an alias

An application can load the model associated with an alias:

``` python
model = mlflow.pyfunc.load_model(
    "models:/llmops-rag-config@champion"
)
```

The URI contains:

-   `models:` --- indicates a Model Registry URI.
-   `llmops-rag-config` --- the registered model name.
-   `@champion` --- the alias whose target version should be loaded.

#### 10.2 Load using a specific version

When a specific version must be pinned, the URI can include the version
number:

``` python
model = mlflow.pyfunc.load_model(
    "models:/llmops-rag-config/2"
)
```

This loads version `2` directly.

#### 10.3 Why aliases are useful

Suppose an application loads:

``` text
models:/llmops-rag-config@champion
```

Initially, `champion` points to version `2`. After version `3` has been
evaluated and approved, the team can move `champion` to version `3`.

The application continues to request `champion`; its code does not need
to be edited just to change the selected registered version.

``` mermaid
flowchart LR
    A[Application] --> B[champion alias]
    B --> C[Version 2]

    D[Promotion decision] --> E[Move champion alias]
    E --> F[Version 3]
    A -. same model URI .-> B
```

**Important:** Moving an alias changes which version the alias resolves
to. It does not rewrite the application code or change the underlying
contents of the registered versions.

### 11. Promotion, Challenger Testing, and Rollback

#### 11.1 From experiment to production

The bootcamp presents a six-step process:

1.  **Experiment:** Run the sweep and log every configuration.
2.  **Pick:** Select a promising candidate run based on the evaluation
    results.
3.  **Register:** Create a registered model version from that run.
4.  **Gate:** Rerun evaluation on a fixed set and verify that the
    candidate meets acceptance thresholds.
5.  **Challenger:** Point a `challenger` alias to the candidate and test
    it.
6.  **Promote:** Move the `champion` alias to the approved version.

``` mermaid
flowchart TD
    A[Experiment and log runs] --> B[Select candidate run]
    B --> C[Register model version]
    C --> D[Run evaluation gate]
    D --> E{Thresholds passed?}
    E -- No --> F[Reject or investigate candidate]
    F --> A
    E -- Yes --> G[Point challenger alias to candidate]
    G --> H[Test candidate]
    H --> I{Approved?}
    I -- No --> J[Keep current champion]
    I -- Yes --> K[Move champion alias to candidate]
```

In a mature deployment, a CI pipeline can automate the evaluation gate.
Promotion should depend on passing defined checks rather than an
informal assumption that a candidate is good.

#### 11.2 What does rollback mean?

Rollback means moving the relevant alias back to a previously approved
model version.

For example:

``` text
Before rollback:
champion -> Version 3

After rollback:
champion -> Version 2
```

The application continues loading the `champion` alias, but that alias
now resolves to version `2`.

This is useful when a newly promoted version causes problems such as:

-   Lower answer quality.
-   Higher latency.
-   Higher cost.
-   Unexpected application behaviour.

#### 11.3 Why alias-based promotion is operationally useful

Alias-based promotion separates the application's model reference from
the specific version selected for use.

The application can consistently request a logical role such as
`champion`. The deployment or model-management process controls which
registered version that role points to.

This supports promotion and rollback without changing the model URI
embedded in application code, provided the application is designed to
resolve the alias at the appropriate time.

### 12. Reproducibility

#### 12.1 What does reproducibility mean?

An experiment is reproducible when another team member can recover the
relevant inputs, environment information, and evaluation procedure and
rerun the experiment with an explainable result.

Recording only the final metric is not enough. A result depends on the
prompt, model configuration, retrieval configuration, data, code,
dependencies, and evaluation procedure.

#### 12.2 Reproducibility checklist

For each important run, record:

-   Prompt files and configuration files in Git and as MLflow artifacts.
-   The Git commit identifier as a run tag.
-   Dependency versions, for example through a `requirements.txt`
    artifact.
-   The fixed evaluation-set version.
-   Temperature and other sampling settings.
-   Retrieval settings such as chunk size and `top_k`.
-   The model or gateway alias used.
-   Relevant model and embedding identifiers.
-   The evaluation metrics and the method used to calculate them.
-   The tracking server location shared by the team.

The practical test is:

> Can another developer reproduce the result using the information in
> MLflow and Git, without asking the original developer what they did?

If the developer needs a conversation to discover an unrecorded setting,
the experiment record is incomplete.

#### 12.3 Example reproducibility record

``` text
Experiment: llmops-rag-prompt-retrieval
Run: rag-topk4-chunk500-v2

Parameters:
  top_k: 4
  chunk_size: 500
  prompt_version: v2
  gateway_alias: chat-default
  temperature: 0.2
  eval_set: rag-eval-v1

Tags:
  git_sha: 3fa9c1e

Metrics:
  retrieval_hit_rate: 0.82
  keyword_recall: 0.74
  latency_ms: 850

Artifacts:
  prompts/
  config.yaml
  requirements.txt
  evaluation_report.json
```

This is an illustrative record. Real runs should use the actual values,
exact dependency versions, and data/evaluation identifiers.

### 13. Operating MLflow Responsibly

#### 13.1 Keep the tracking service private

An open-source MLflow server may not provide authentication by default
in a given deployment configuration. Do not assume that the Web UI or
API is protected.

For a shared or production environment:

-   Keep the service on a private network or behind an authenticated
    access layer.
-   Configure appropriate authorization and network restrictions.
-   Check the security features and defaults of the MLflow version being
    deployed.

#### 13.2 Never log secrets

Never store the following as parameters, tags, or artifacts:

-   API keys.
-   Access tokens.
-   Passwords.
-   Private credentials.
-   `.env` files containing secrets.

Use environment variables or an appropriate secrets-management system to
supply credentials to applications.

Example:

``` python
import os

api_key = os.environ["LLM_API_KEY"]
```

Do not print the key or log its value in MLflow.

#### 13.3 Consider sensitive data in prompts and outputs

Prompts and model outputs saved as artifacts may contain customer text
or other sensitive information.

Before logging them, define:

-   Which data may be stored.
-   Whether sensitive values must be removed or masked.
-   Who can access the tracking server and artifact store.
-   How long the artifacts should be retained.
-   Whether the evaluation data is permitted in the selected
    environment.

Do not assume that an artifact is safe merely because it is stored in
MLflow.

#### 13.4 Back up metadata and artifacts

A complete backup strategy must account for both:

1.  The backend database containing run metadata and registry
    information.
2.  The artifact store containing prompts, configurations, plots, and
    model files.

Backing up only the database may leave the team without the files needed
to reproduce or load a run. Backing up only the artifacts may leave the
team without the associated run and registry metadata.

### 14. Hands-on Lab: Track and Compare Experiments

#### 14.1 Lab objective

The lab demonstrates how to:

-   Start an MLflow server.
-   Run a sweep that creates nine experiment runs.
-   Inspect the runs in the Web UI.
-   Compare the runs.
-   Find the registered model.
-   Set the `champion` alias.
-   Load the model through that alias.

#### 14.2 Step 1 --- Start the MLflow server

``` bash
docker compose \
  -f mlflow/docker-compose.mlflow.yml \
  up -d

docker container ls
```

#### 14.3 Step 2 --- Install MLflow and configure the tracking URI

``` bash
pip install mlflow

export MLFLOW_TRACKING_URI=http://localhost:5000
```

On Windows PowerShell:

``` powershell
$env:MLFLOW_TRACKING_URI = "http://localhost:5000"
```

#### 14.4 Step 3 --- Run the experiment sweep

``` bash
python mlflow/track_experiments.py
```

The lab script creates nine runs. Each run represents a configuration in
the experiment sweep.

#### 14.5 Step 4 --- Explore and compare

Open:

``` text
http://localhost:5000
```

Then:

1.  Open the experiment.
2.  Add useful parameter and metric columns.
3.  Open an individual run and inspect its artifacts.
4.  Select the nine runs.
5.  Open the Compare view.
6.  Determine which parameter appears to have influenced the metric.

The lab also asks you to identify the best run and understand how its
configuration relates to the recorded result.

#### 14.6 Step 5 --- Set the registered model alias

The bootcamp demonstrates:

``` python
from mlflow import MlflowClient

client = MlflowClient()

client.set_registered_model_alias(
    "llmops-rag-config",
    "champion",
    1
)
```

Use a version number that actually exists in the Models tab. The lab
script registers a model version at the end of the sweep, so verify the
available version before setting the alias.

#### 14.7 Step 6 --- Load the model by alias

``` python
import mlflow

model = mlflow.pyfunc.load_model(
    "models:/llmops-rag-config@champion"
)
```

The application now loads whichever registered version the `champion`
alias currently points to.

#### 14.8 Stretch exercise

Extend the sweep with a third parameter, such as:

-   `temperature`, or
-   `prompt_version`.

Alternatively, log the gateway alias with each run. Compare the results
and explain what changed.

### 15. Troubleshooting Common MLflow Problems

  -----------------------------------------------------------------------------
  Symptom                 Likely cause            What to check
  ----------------------- ----------------------- -----------------------------
  Runs do not appear in   `MLFLOW_TRACKING_URI`   Run
  the UI and a local      was not set in the      `echo $MLFLOW_TRACKING_URI`
  `mlruns` folder appears terminal running the    and verify the URI.
                          script                  

  Connection refused on   Server is not running   Check `docker container ls`
  port `5000`             or has not finished     and container logs.
                          starting                

  Permission denied when  Client is attempting to Review artifact serving and
  logging to `/mlflow`    write to a server-side  storage configuration for the
                          artifact path it cannot deployed MLflow setup.
                          access                  

  Model is registered,    Alias is missing or     Inspect the Models tab and
  but the application     points to the wrong     verify the alias target.
  does not load the       version                 
  expected version                                

  All nine lab runs look  The lab uses fake       This is expected in the
  similar                 models whose offline    teaching lab; real models
                          results vary little     behind the gateway can
                                                  produce meaningful
                                                  differences.

  `pip install mlflow` is MLflow and its          Create a fresh virtual
  slow or causes          dependencies may        environment and install the
  dependency conflicts    conflict with packages  required packages there.
                          in a shared Python      
                          environment             
  -----------------------------------------------------------------------------

#### 15.1 Example: use a clean Python virtual environment

``` bash
python -m venv .venv

# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install mlflow
```

### 16. Interview Preparation --- Important Questions and Answers

#### 16.1 What is MLflow?

MLflow is an open-source platform for managing the machine-learning
lifecycle. In experiment tracking, it records runs, parameters, metrics,
tags, and artifacts so that experiments can be compared and reproduced.
Its Model Registry manages named models, versions, and aliases,
supporting controlled promotion and rollback.

#### 16.2 What is the difference between an experiment and a run?

An experiment is a named group of related runs investigating a
particular question. A run is one execution within that experiment,
representing one configuration and its results.

For example, `llmops-rag-prompt-retrieval` can be an experiment, while
`topk4-chunk500` is one run inside it.

#### 16.3 What is the difference between a parameter and a metric?

A parameter is an input setting selected for an experiment, such as
`top_k=4` or `chunk_size=500`. A metric is a measured result, such as
`keyword_recall=0.74` or `latency_ms=850`.

In short, parameters describe what was used; metrics describe what was
measured.

#### 16.4 What is a tag in MLflow?

A tag is descriptive metadata attached to an experiment or run. It helps
identify, search, and filter runs. For example, `git_sha=3fa9c1e`
records the Git commit associated with a run.

#### 16.5 What is an artifact?

An artifact is a file or directory associated with a run. Examples
include prompt files, configuration files, plots, evaluation reports,
dependency files, and model files.

#### 16.6 Where does MLflow store run metadata and artifacts?

MLflow uses a backend store for structured metadata such as parameters,
metrics, tags, and registry information. It uses an artifact store for
files such as prompts, configurations, plots, and models.

For example, a deployment may use PostgreSQL for the backend store and
S3 for artifacts.

#### 16.7 Why should we log the Git commit and prompt files for every run?

The Git commit identifies the code version used by the experiment.
Prompt files preserve the exact prompt content. Together with
configuration, dependency versions, and evaluation-data versions, they
help another developer reproduce the run and understand why it produced
a particular result.

#### 16.8 Why is a fixed evaluation set important when comparing runs?

If different runs use different evaluation questions or documents, their
scores may not be directly comparable. Keeping the evaluation set fixed
helps isolate the effect of configuration changes. A separate evaluation
strategy is also needed to reduce the risk of overfitting to the same
set.

#### 16.9 Why should we not trust a small difference between two runs?

A small evaluation set can produce noisy scores. A small difference may
be caused by evaluation variability rather than a real improvement.
Rerun the best candidates, inspect multiple metrics, and evaluate the
result across a sufficiently representative set.

#### 16.10 What is the Model Registry?

The Model Registry is the MLflow component that manages named models and
their versions. It links registered versions to the runs that produced
them and supports aliases, descriptions, and tags. It helps teams
identify, promote, and roll back model versions.

#### 16.11 What is the difference between a model version and an alias?

A model version is a specific numbered version, such as version `2`. An
alias is a movable name, such as `champion`, that points to a version.
The team can move the alias to a different version without changing the
alias-based model URI in the application.

#### 16.12 Why use an alias such as `champion` instead of hard-coding a version?

An alias decouples application code from the exact version selected for
use. The application can load `models:/llmops-rag-config@champion`,
while the deployment process moves `champion` to a newly approved
version or back to a previous one.

#### 16.13 How do you roll back a model in MLflow?

Move the alias used by the application, such as `champion`, from the
problematic version back to a previously approved version. The
application continues to request the same alias, but the alias resolves
to the previous version.

#### 16.14 How would you track a RAG experiment in MLflow?

I would create an experiment for the RAG evaluation and create one run
per configuration. I would log retrieval settings such as `top_k` and
chunk size, prompt version, embedding model, gateway alias, and sampling
settings as parameters. I would log retrieval and answer-quality scores,
latency, and cost as metrics. I would tag the run with the Git commit
and evaluation-set version, and upload prompts, configuration,
dependency files, and evaluation reports as artifacts. I would then
compare runs using the same evaluation set and rerun the best candidate
before registering it.

#### 16.15 How would you promote a new model version safely?

I would select a promising run, register its model artifact as a new
version, and run a fixed evaluation gate against defined thresholds. I
would point a `challenger` alias to the candidate and test it. Once it
passes the required checks and is approved, I would move the `champion`
alias to the new version. If the new version causes issues, I would move
`champion` back to the previous approved version.

#### 16.16 What should not be logged in MLflow?

API keys, access tokens, passwords, and other secrets should never be
logged as parameters, tags, or artifacts. Customer text and model
outputs may also contain sensitive data, so teams must define what can
be logged and control access to the tracking server and artifact store.

### 17. Key Takeaways

1.  **Track every run:** Use a shared tracking server so experiment
    information does not live only on one developer's laptop.
2.  **Record what is needed for reproduction:** Preserve prompts,
    configuration, Git commit, dependency versions, evaluation-data
    version, and sampling settings.
3.  **Separate metadata from files:** Store structured run metadata in
    the backend store and file-based content in the artifact store.
4.  **Compare experiments carefully:** Keep the evaluation set fixed,
    avoid changing multiple variables when isolating an effect, inspect
    multiple metrics, and rerun the best candidate.
5.  **Register what you promote:** Registered model versions should link
    back to the run that produced them.
6.  **Use aliases for deployment roles:** An alias such as `champion`
    identifies the selected version without hard-coding its version
    number into application code.
7.  **Promote and roll back by moving aliases:** This allows the
    application to keep using the same alias-based URI.
8.  **Protect tracking data:** Keep the service private, never log
    secrets, consider sensitive prompt/output content, and back up both
    metadata and artifacts.

### 18. Quick Revision Sheet

  -----------------------------------------------------------------------
  Term                                One-line explanation
  ----------------------------------- -----------------------------------
  MLflow                              Open-source platform for experiment
                                      tracking and model lifecycle
                                      management.

  Tracking Server                     Central service that receives and
                                      serves MLflow tracking information.

  Experiment                          Named group of related runs.

  Run                                 One execution with one
                                      configuration and its recorded
                                      results.

  Parameter                           Input setting selected for a run.

  Metric                              Numeric result measured during or
                                      after a run.

  Tag                                 Descriptive label or metadata used
                                      to identify/filter runs.

  Artifact                            File or directory associated with a
                                      run.

  Backend store                       Database or tracking store for
                                      structured metadata.

  Artifact store                      Filesystem or object store for run
                                      files and model artifacts.

  Model Registry                      Component for managing named models
                                      and versions.

  Model version                       Numbered registered version of a
                                      model.

  Alias                               Movable name pointing to a
                                      registered model version.

  `champion`                          Example alias for the currently
                                      selected version.

  `challenger`                        Example alias for a candidate being
                                      evaluated.

  Reproducibility                     Ability to recover the inputs and
                                      environment needed to rerun an
                                      experiment.

  Rollback                            Move the application-facing alias
                                      back to a previous version.
  -----------------------------------------------------------------------

### 19. Day 6 Wrap-up and Preparation for Day 7

Before moving to Day 7:

-   Finish the experiment-tracking lab.
-   Record the best run and the registered model version.
-   Commit source code to Git.
-   Do not commit generated `mlruns` data or the MLflow database file to
    the source repository.
-   Create Colab or Kaggle and Hugging Face accounts for the upcoming
    fine-tuning exercises.
-   Keep every token in an environment variable or an appropriate
    secrets manager; never commit tokens to Git.

**Coming up in Day 7 --- Fine-Tuning Operations:**

-   When to fine-tune and when not to fine-tune.
-   LoRA and QLoRA using PEFT and TRL.
-   Datasets, checkpoints, and adapters.
-   Tracking a fine-tuning run in MLflow.

The next lab will fine-tune a small model on Colab or Kaggle and track
the training run in MLflow.
