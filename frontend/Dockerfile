# =============================================================================
# Dockerfile — React + Vite Frontend (AI Virtual Assistant Chatbot)
# =============================================================================
# This Dockerfile uses a TWO-STAGE build strategy:
#
#   Stage 1  "builder"  →  Node.js environment that compiles the React SPA into
#                           static assets (HTML, CSS, JS bundles) using Vite.
#   Stage 2  "runner"   →  Minimal Nginx image that serves those static assets.
#
# Why two stages?
#   Node.js (with node_modules ~200-500 MB) is ONLY needed to build the app.
#   At runtime, we only need a web server to serve plain static files.
#   The final image is ~25 MB instead of ~500 MB — a 95% size reduction.
# =============================================================================


# -----------------------------------------------------------------------------
# STAGE 1 — builder
# Install Node dependencies and compile the React + Vite application.
# -----------------------------------------------------------------------------

# FROM  —  Use the official Node.js 20 image based on Alpine Linux.
#   node:20-alpine  →  Alpine is an extremely minimal Linux distro (~5 MB base).
#                      It is preferred for build stages because it is fast to pull
#                      and has a tiny footprint.
#   AS builder      →  Name this stage "builder" for reference in Stage 2.
FROM node:20-alpine AS builder

# WORKDIR  —  Set and create /app as the working directory for all instructions
#             that follow in this stage.
WORKDIR /app

# COPY  —  Copy ONLY the package manifest files first.
#   package.json       →  Lists all npm dependencies and scripts (dev & prod).
#   package-lock.json  →  The exact, locked dependency tree for reproducible installs.
#
#   Copying these before the source code is the "dependency caching trick":
#     If package.json and package-lock.json have NOT changed, Docker reuses the
#     cached `npm ci` layer and skips the slow dependency download entirely.
#     Only when you add/remove a package do dependencies get reinstalled.
COPY package.json package-lock.json ./

# RUN  —  Install all npm dependencies.
#   `npm ci` (clean install) is preferred over `npm install` in CI/Docker because:
#     • It reads ONLY from package-lock.json — guaranteed reproducible install.
#     • It deletes node_modules first if it exists, then installs fresh.
#     • It fails loudly if package-lock.json is out of sync with package.json.
RUN npm ci

# COPY  —  Copy the rest of the application source code into the image.
#   The first `.` is the build context (./frontend on the host).
#   The second `.` is the WORKDIR (/app inside the container).
#   Because .dockerignore excludes node_modules/ and dist/, those heavy directories
#   on the host are NOT sent to the Docker daemon, keeping builds fast.
COPY . .

# ARG  —  Declares a build-time variable.
#   VITE_API_URL is the base URL of the backend API that the React app will call.
#   It can be overridden at build time:  docker build --build-arg VITE_API_URL=...
#   Default is /api so that Nginx reverse proxy routes the request to the backend.
ARG VITE_API_URL=/api

# ENV  —  Expose the build argument as an environment variable.
#   Vite automatically injects all VITE_* env variables into the compiled bundle
#   at build time (they become constants baked into the JS output).
ENV VITE_API_URL=$VITE_API_URL

# RUN  —  Execute the production build using the script defined in package.json.
#   `npm run build`  →  Runs `vite build` which:
#     • Transpiles JSX/JS with Babel/SWC
#     • Bundles all modules with Rollup (Vite's bundler)
#     • Minifies JS & CSS
#     • Outputs optimised static files to the /app/dist directory
RUN npm run build


# -----------------------------------------------------------------------------
# STAGE 2 — runner
# Serve the compiled static assets via Nginx.
# -----------------------------------------------------------------------------

# FROM  —  Start from a FRESH, minimal Nginx image.
#   nginx:alpine  →  The official Nginx image on Alpine Linux (~25 MB total).
#                    It has ZERO Node.js, no npm, no source code — only Nginx.
FROM nginx:alpine AS runner

# LABEL  —  Attaches metadata to the image for auditing and tooling.
LABEL maintainer="AI Chatbot DevOps Team" \
      version="1.0.0" \
      description="React + Vite frontend served by Nginx for AI Virtual Assistant"

# RUN  —  Remove the default Nginx configuration file that ships with the image.
#   Nginx's default config serves a generic "Welcome to nginx!" page on port 80.
#   We replace it with our custom config that handles SPA routing and API proxying.
RUN rm /etc/nginx/conf.d/default.conf

# COPY --from=builder  —  Copy the compiled static assets from the "builder" stage.
#   /app/dist          →  Where Vite placed the compiled output in Stage 1.
#   /usr/share/nginx/html  →  Nginx's default document root; it serves files here.
#
#   What gets copied: index.html + hashed JS/CSS bundles (e.g., index-Bx3k9.js).
COPY --from=builder /app/dist /usr/share/nginx/html

# COPY  —  Copy our custom Nginx server configuration.
#   nginx.conf  →  Configures Nginx to:
#     1. Serve the React SPA and handle client-side routing (try_files fallback)
#     2. Enable gzip compression for faster asset delivery
#     3. Set correct cache headers for static assets
#   This file is embedded directly in the frontend image for self-containment.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# EXPOSE  —  Documents that the container listens on port 80 (HTTP).
#             Nginx serves on port 80 by default.
#             Actual port publishing is handled by docker-compose or `-p 80:80`.
EXPOSE 80

# HEALTHCHECK  —  Periodically verify that Nginx is up and responding to HTTP.
#   wget --quiet --tries=1 --spider  →  Sends a HEAD request silently.
#                                        Returns 0 on HTTP 2xx/3xx, non-zero on error.
#   We use wget (pre-installed on Alpine) instead of curl to avoid an extra package.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget --quiet --tries=1 --spider http://localhost/ || exit 1

# CMD  —  Run Nginx in the foreground.
#   `nginx -g "daemon off;"`  →  By default Nginx forks itself into the background
#                                  as a daemon and the main process exits.  Docker
#                                  requires the main process (PID 1) to stay alive;
#                                  "daemon off;" forces Nginx to stay in the foreground
#                                  so Docker knows the container is still running.
CMD ["nginx", "-g", "daemon off;"]
