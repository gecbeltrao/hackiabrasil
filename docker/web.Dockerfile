# Stage 1: Export Expo web bundle
FROM node:22 AS builder

ARG EXPO_PUBLIC_API_URL=http://localhost:8000
ARG EXPO_PUBLIC_USE_MOCK=false
ENV EXPO_PUBLIC_API_URL=${EXPO_PUBLIC_API_URL} \
    EXPO_PUBLIC_USE_MOCK=${EXPO_PUBLIC_USE_MOCK} \
    CI=1

WORKDIR /app

COPY app/package.json app/package-lock.json ./
RUN npm ci

COPY app/ ./
RUN npx expo export --platform web

# Stage 2: Serve static SPA with nginx
FROM nginx:alpine

RUN printf '%s\n' \
    'server {' \
    '    listen 80;' \
    '    server_name _;' \
    '    root /usr/share/nginx/html;' \
    '    index index.html;' \
    '    location / {' \
    '        try_files $uri $uri/ /index.html;' \
    '    }' \
    '}' \
    > /etc/nginx/conf.d/default.conf

COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=15s --timeout=5s --start-period=5s --retries=3 \
    CMD wget -qO- http://127.0.0.1/ >/dev/null 2>&1 || exit 1
