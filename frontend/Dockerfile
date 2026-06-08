# Stage 1: build
FROM node:20-alpine AS builder

WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: serve via nginx
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
# nginx config will be mounted from the root nginx/ directory
EXPOSE 80
