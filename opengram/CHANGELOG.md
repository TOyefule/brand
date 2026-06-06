# Changelog

All notable changes to OpenGram are documented here.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning follows [Semantic Versioning](https://semver.org/).

---

## [Unreleased]

---

## [0.1.0] — 2026-06-06

### Added

#### Backend (Spring Boot 3 / Java 21)
- JWT-based stateless authentication — register and login endpoints returning signed tokens
- Username validation: alphanumeric + underscores, 3–30 characters, enforced at DB and API level
- JPA entities: `User`, `Post`, `Follow`, `Like`, `Comment`, `SavedPost`, `Conversation`, `Message` with indexes and unique constraints
- `UserRepository`, `PostRepository`, `FollowRepository`, `LikeRepository`, `CommentRepository`, `SavedPostRepository`, `ConversationRepository`, `MessageRepository`
- Cursor-based feed pagination via JPQL (`findFeedForUser`) — prevents memory leaks on long scroll sessions
- Cursor-based message history pagination for DM threads
- AWS S3 integration (`StorageService`) for image and avatar uploads; automatic key sanitisation
- `AuthService` — supports login by username **or** email
- `UserService` — follow/unfollow, profile update, avatar upload with old-file cleanup
- `PostService` — create, read, delete, feed, per-user post list
- `EngagementService` — toggle like, toggle save, add/list comments
- `MessagingService` — send message (creates conversation on first contact), inbox list, paginated history, mark-as-read
- REST controllers: `AuthController`, `UserController`, `UserPostController`, `PostController`, `ConversationController`
- `GlobalExceptionHandler` — structured JSON error responses for validation, not-found, forbidden, and general errors
- Spring WebSocket / STOMP endpoint at `/ws/chat` (SockJS fallback)
- JWT authentication on WebSocket CONNECT frame via channel interceptor
- `ChatController` WebSocket handlers: `SEND_MESSAGE`, `TYPING_START`/`TYPING_STOP`, `MARK_READ`
- CORS configuration driven by `CORS_ORIGINS` environment variable
- `application.properties` fully externalised via environment variables (`DATABASE_URL`, `JWT_SECRET`, `S3_BUCKET`, `AWS_REGION`, `PORT`, `CORS_ORIGINS`)

#### Frontend (React 18 + Vite + Tailwind CSS)
- Vite dev server with `/api` and `/ws` proxy to backend at `:8080`
- Tailwind CSS with custom brand colour and system font stack
- Zustand auth store persisted to `localStorage` (token + user summary)
- Axios client with automatic `Authorization` header injection and 401-redirect-to-login interceptor
- API modules: `auth`, `users`, `posts`, `conversations`
- `useWebSocket` hook — SockJS + STOMP client with auto-reconnect (5 s), subscribes to `/user/queue/messages`, `/user/queue/typing`, `/user/queue/read`
- `useInfiniteScroll` hook — IntersectionObserver sentinel pattern for memory-safe infinite scroll
- Client-side image compression via `browser-image-compression` before upload
- Canvas-based aspect-ratio enforcement: 1:1 (Square, 1080 × 1080 px) and 4:5 (Portrait, 864 × 1080 px)
- `ImageUploader` component — drag-and-drop or tap, live preview, ratio toggle
- `PostCard` component with:
  - Double-tap-to-like with animated fading heart overlay
  - Like debouncing (400 ms) to prevent API spamming
  - Optimistic like / save state updates
- `CommentSection` component — live comment list + inline post form
- `PostGrid` component — 3-column square-cropped gallery with hover overlay showing counts
- `Avatar` component — falls back to initials when no image is set
- `Navbar` — fixed top bar with Feed, New Post, Messages, Profile, and Logout links
- Pages: `LoginPage`, `RegisterPage`, `FeedPage`, `PostPage`, `ProfilePage`, `UploadPage`, `InboxPage`, `ChatPage`
- Upload progress bar: simulated smooth progress up to 90 %, snaps to 100 % on server acknowledgement
- Optimistic DM send — message appears immediately at reduced opacity; resolves on WebSocket echo
- Typing indicator: animated `...` bouncing dots, auto-hides after 3 s of silence
- Follow/unfollow with instant optimistic counter update and rollback on error
- Private routes — unauthenticated users redirected to `/login`

#### Documentation
- `opengram/README.md` — architecture overview, prerequisites, quick-start, full environment variable table, REST API reference, WebSocket event reference
- `opengram/CHANGELOG.md` — this file

---

[Unreleased]: https://github.com/TOyefule/brand/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/TOyefule/brand/releases/tag/v0.1.0
