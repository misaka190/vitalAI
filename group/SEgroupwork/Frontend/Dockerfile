# syntax=docker/dockerfile:1
#
# VitalAI web dashboard (Vue 3 + Vite). Multi-stage build: compile the SPA,
# then serve the static assets with nginx.
#
# Licensed under the Apache License, Version 2.0.

FROM node:22-alpine AS build

WORKDIR /app

# Install dependencies with a reproducible, cache-friendly layer.
COPY package.json package-lock.json ./
RUN npm ci

# Build the production bundle. VITE_MODEL_SERVICE_URL is baked in at build
# time; override it via a build arg if the model service is not reachable at
# the default http://127.0.0.1:7891 from the browser.
ARG VITE_MODEL_SERVICE_URL=http://127.0.0.1:7891
ENV VITE_MODEL_SERVICE_URL=${VITE_MODEL_SERVICE_URL}

COPY . .
RUN npm run build-only

FROM nginx:1.27-alpine AS runtime

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://127.0.0.1:8080/ >/dev/null 2>&1 || exit 1

CMD ["nginx", "-g", "daemon off;"]
