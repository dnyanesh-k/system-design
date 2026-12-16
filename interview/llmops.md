# MLOps & Production RAG Notes

## Table of Contents
1. [1. LLMOps Foundations & Environment Setup](#1-llmops-foundation-and-env-setup)
2. [2. Docker 1](#2-docker-1)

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
