# OpenGram

A lightweight, high-performance photo-sharing app replicating Instagram's core mechanics — built with **React + Tailwind CSS** on the frontend and **Spring Boot + PostgreSQL** on the backend.

## Architecture

```
opengram/
├── backend/     # Spring Boot 3 · Java 21 · PostgreSQL · AWS S3 · WebSockets (STOMP)
└── frontend/    # React 18 · Vite · Tailwind CSS · Zustand · SockJS/STOMP
```

## Features

| Area | Capability |
|------|-----------|
| **Auth** | JWT-based stateless login/register; username regex validation |
| **Upload** | Client-side compression, 1:1 / 4:5 crop enforcement, S3 storage, upload progress bar |
| **Feed** | Chronological feed of followed accounts; cursor-based infinite scroll |
| **Engagement** | Double-tap to like (heart overlay), like debouncing, comments, save/bookmark |
| **Social graph** | Follow / Unfollow with optimistic UI |
| **Profile** | 3-column post grid, bio (150 char), follower/following counts |
| **DMs** | Real-time messaging via STOMP/WebSocket; typing indicators; read receipts; optimistic send |

## Prerequisites

- Java 21
- Maven 3.9+
- Node 20+
- PostgreSQL 15+
- AWS credentials with S3 access (or use LocalStack for local dev)

## Quick Start

### Backend

```bash
cd backend

# Configure environment (copy and edit)
export DATABASE_URL=jdbc:postgresql://localhost:5432/opengram
export DATABASE_USER=opengram
export DATABASE_PASSWORD=opengram
export JWT_SECRET=your-secret-at-least-32-chars
export S3_BUCKET=opengram-media
export AWS_REGION=us-east-1

mvn spring-boot:run
# API available at http://localhost:8080
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# UI available at http://localhost:5173
```

The Vite dev server proxies `/api` and `/ws` to `:8080`.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `jdbc:postgresql://localhost:5432/opengram` | PostgreSQL JDBC URL |
| `DATABASE_USER` | `opengram` | DB username |
| `DATABASE_PASSWORD` | `opengram` | DB password |
| `JWT_SECRET` | (insecure default) | ≥32-char HMAC secret |
| `S3_BUCKET` | `opengram-media` | S3 bucket name |
| `AWS_REGION` | `us-east-1` | AWS region |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed origins |
| `PORT` | `8080` | Server port |

## REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Login → JWT |
| GET | `/api/users/{username}` | Get profile |
| GET | `/api/users/{username}/posts` | Get user's posts |
| PATCH | `/api/users/me` | Update bio/website |
| POST | `/api/users/me/avatar` | Upload avatar |
| POST | `/api/users/{id}/follow` | Follow user |
| DELETE | `/api/users/{id}/follow` | Unfollow user |
| POST | `/api/posts` | Create post |
| GET | `/api/posts/feed` | Paginated feed |
| GET | `/api/posts/{id}` | Get single post |
| DELETE | `/api/posts/{id}` | Delete post |
| POST | `/api/posts/{id}/like` | Toggle like |
| POST | `/api/posts/{id}/save` | Toggle save |
| GET | `/api/posts/{id}/comments` | List comments |
| POST | `/api/posts/{id}/comment` | Add comment |
| GET | `/api/conversations` | DM inbox |
| GET | `/api/conversations/{id}/messages` | Message history |
| POST | `/api/conversations/{id}/read` | Mark as read |

## WebSocket (STOMP over SockJS)

Connect to: `ws://localhost:8080/ws/chat`  
Auth: send `Authorization: Bearer <token>` in CONNECT headers.

| Event | Destination | Description |
|-------|-------------|-------------|
| Send message | `/app/chat.send` | `{ recipientId, text }` |
| Receive message | `/user/queue/messages` | Incoming `MessageResponse` |
| Typing | `/app/chat.typing` | `{ recipientId, typing }` |
| Read receipt | `/app/chat.read` | `{ conversationId, otherUserId }` |
