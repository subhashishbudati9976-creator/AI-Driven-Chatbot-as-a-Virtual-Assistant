# Stage 1: Build React Vite SPA
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package descriptors and install dependencies
COPY package.json ./
RUN npm install

# Copy source files and build for production
COPY . .
RUN npm run build

# Stage 2: Serve compiled static assets via lightweight Nginx
FROM nginx:alpine AS runner

# Copy compiled static assets from builder stage
COPY --from=builder /app/dist /usr/share/nginx/html

# Expose port 80
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
