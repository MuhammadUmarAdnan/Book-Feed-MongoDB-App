# Note
This project is a very basic one and was made entirely to understand the basics of Docker and its workflow.

# BookFeed

A social book recommendation web application built with Flask and MongoDB. Users can register, share book recommendations, search the feed, and interact through comments—all backed by a document-oriented database.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start with Docker Compose](#quick-start-with-docker-compose)
- [Running with Docker](#running-with-docker)
- [Local Development Setup](#local-development-setup)
- [Environment Variables](#environment-variables)
- [Project Structure](#project-structure)
- [MongoDB Collections](#mongodb-collections)
- [API Endpoints](#api-endpoints)
- [Docker Hub](#docker-hub)
- [License](#license)

## Features

- **User authentication** — Register, login, and logout with hashed passwords
- **Book recommendations** — Post, edit, and delete your own recommendations
- **Comments** — Add, edit, and delete comments on recommendations
- **Search** — Case-insensitive title search with live filtering
- **Responsive UI** — Modern dark-themed interface built with Bootstrap 5

## Tech Stack

| Layer        | Technology                          |
| ------------ | ----------------------------------- |
| Backend      | Python 3.9, Flask, Flask-Login      |
| Database     | MongoDB (PyMongo)                   |
| Frontend     | Jinja2 templates, Bootstrap 5, JS   |
| Security     | Werkzeug password hashing           |
| Containerization | Docker, Docker Compose          |

## Architecture

```
┌─────────────┐     HTTP :5000     ┌─────────────┐     MongoDB Wire Protocol     ┌─────────────┐
│   Browser   │ ◄──────────────► │  Flask App  │ ◄──────────────────────────► │   MongoDB   │
│  (BookFeed) │                    │   (app.py)  │                              │  (bookfeed) │
└─────────────┘                    └─────────────┘                              └─────────────┘
```

The Flask application connects to MongoDB using a configurable `MONGO_URI`. In Docker Compose, the app service talks to a dedicated `mongo` container on the internal network.

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/) (recommended)
- **Or**, for local development without Docker:
  - Python 3.9+
  - MongoDB 6.x+ running locally on port `27017`

## Quick Start with Docker Compose

The fastest way to run the full stack (app + MongoDB):

```bash
git clone <repository-url>
cd mongoDB_project
docker compose up --build
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

To run in the background:

```bash
docker compose up -d --build
```

Stop and remove containers:

```bash
docker compose down
```

To also remove the MongoDB data volume:

```bash
docker compose down -v
```

## Running with Docker

The application image contains only the Flask app. **MongoDB must be running separately** and reachable via `MONGO_URI`.

### Pull and run (standalone)

Replace `yourusername/bookfeed` with your Docker Hub image name.

**1. Start MongoDB**

```bash
docker run -d \
  --name bookfeed-mongo \
  -p 27017:27017 \
  -v bookfeed_data:/data/db \
  mongo:latest
```

**2. Start the BookFeed app**

```bash
docker run -d \
  --name bookfeed-app \
  -p 5000:5000 \
  -e MONGO_URI=mongodb://host.docker.internal:27017/bookfeed \
  -e SECRET_KEY=your_secure_secret_key \
  yourusername/bookfeed:latest
```

> **Note (Linux):** Replace `host.docker.internal` with the host machine IP, or run both containers on a shared Docker network and use the MongoDB container name as the host (e.g. `mongodb://bookfeed-mongo:27017/bookfeed`).

**3. Access the application**

Open [http://localhost:5000](http://localhost:5000).

### Build the image locally

```bash
docker build -t bookfeed:latest .
docker run -d \
  --name bookfeed-app \
  -p 5000:5000 \
  -e MONGO_URI=mongodb://host.docker.internal:27017/bookfeed \
  -e SECRET_KEY=your_secure_secret_key \
  bookfeed:latest
```

## Local Development Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd mongoDB_project
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Start MongoDB** (if not already running)

   Ensure MongoDB is available at `mongodb://localhost:27017`.

5. **Set environment variables (optional)**

   ```bash
   # Windows (PowerShell)
   $env:MONGO_URI="mongodb://localhost:27017/bookfeed"
   $env:SECRET_KEY="your_dev_secret_key"

   # macOS / Linux
   export MONGO_URI="mongodb://localhost:27017/bookfeed"
   export SECRET_KEY="your_dev_secret_key"
   ```

6. **Run the application**

   ```bash
   python app.py
   ```

   Visit [http://localhost:5000](http://localhost:5000).

## Environment Variables

| Variable     | Required | Default                              | Description                                      |
| ------------ | -------- | ------------------------------------ | ------------------------------------------------ |
| `MONGO_URI`  | No       | `mongodb://localhost:27017/bookfeed` | MongoDB connection string including database name |
| `SECRET_KEY` | No       | `dev_secret_key`                     | Flask session secret; **change in production**   |

## Project Structure

```
mongoDB_project/
├── app.py                 # Flask application and routes
├── requirements.txt       # Python dependencies
├── Dockerfile             # Application container image
├── docker-compose.yml     # Multi-container setup (app + MongoDB)
├── templates/
│   ├── base.html          # Base layout and navigation
│   ├── index.html         # Home feed, search, comments
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   └── post.html          # Create recommendation page
└── README.md
```

## MongoDB Collections

| Collection         | Purpose                                      |
| ------------------ | -------------------------------------------- |
| `users`            | User accounts (username, hashed password)    |
| `recommendations`  | Book posts (title, author, description, review) |
| `comments`         | Comments linked to recommendations           |

Deleting a recommendation also removes all associated comments (cascading delete).

## API Endpoints

| Method | Route                      | Auth     | Description                    |
| ------ | -------------------------- | -------- | ------------------------------ |
| GET    | `/`                        | Public   | Home feed with optional search |
| GET    | `/search?q=`               | Public   | JSON search results            |
| GET/POST | `/register`              | Public   | User registration              |
| GET/POST | `/login`                 | Public   | User login                     |
| GET    | `/logout`                  | Required | User logout                    |
| GET/POST | `/post`                  | Required | Create recommendation          |
| POST   | `/edit_post/<post_id>`     | Required | Edit own recommendation        |
| POST   | `/delete_post/<post_id>`   | Required | Delete own recommendation      |
| POST   | `/comment/<rec_id>`        | Required | Add comment                    |
| POST   | `/edit_comment/<comment_id>` | Required | Edit own comment           |
| POST   | `/delete_comment/<comment_id>` | Required | Delete own comment         |

## Docker Hub

Use the content below when publishing the image on Docker Hub.

### Short Description (256 characters max)

```
Flask + MongoDB social book recommendation app. Run with MONGO_URI and SECRET_KEY. Exposes port 5000. Requires a separate MongoDB instance. See README for docker run examples.
```

### Full Overview (Docker Hub README)

Copy everything between the markers below into the **Full Description** field on Docker Hub.

---

**BookFeed** is a Flask web application for sharing and discovering book recommendations. It stores users, posts, and comments in MongoDB.

### Supported Tags

- `latest` — Stable release

### What This Image Contains

This image runs the **Flask application only**. MongoDB is **not** included. You must provide a running MongoDB instance and set `MONGO_URI` accordingly.

### Quick Start

**Step 1 — Start MongoDB**

```bash
docker run -d \
  --name bookfeed-mongo \
  -p 27017:27017 \
  -v bookfeed_data:/data/db \
  mongo:latest
```

**Step 2 — Run BookFeed**

```bash
docker run -d \
  --name bookfeed-app \
  -p 5000:5000 \
  -e MONGO_URI=mongodb://host.docker.internal:27017/bookfeed \
  -e SECRET_KEY=change_me_in_production \
  yourusername/bookfeed:latest
```

**Step 3 — Open the app**

Go to **http://localhost:5000**, register an account, and start posting recommendations.

### Environment Variables

| Variable     | Default                              | Description                    |
| ------------ | ------------------------------------ | ------------------------------ |
| `MONGO_URI`  | `mongodb://localhost:27017/bookfeed` | MongoDB connection string      |
| `SECRET_KEY` | `dev_secret_key`                     | Flask session key (required in production) |

### Ports

| Port  | Protocol | Description        |
| ----- | -------- | ------------------ |
| 5000  | TCP      | Web application UI |

### Recommended: Docker Compose

For a one-command setup with both app and database, use the project's `docker-compose.yml` from the GitHub repository:

```bash
docker compose up --build
```

### Source

Repository: `<repository-url>`

---

## License

This project was developed as part of an Advanced Database Systems course lab (MongoDB). Use and modify for educational purposes.
