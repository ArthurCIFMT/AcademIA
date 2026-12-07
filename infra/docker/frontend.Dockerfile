FROM node:24.22.3-bookworm-slim@sha256:873f586f3794f52281bd039bf02c048a0be08fde619338f9941bad1eb6b34530 AS build
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm install --global --no-audit --no-fund npm@11.6.2 && npm ci --no-audit --no-fund
COPY frontend/ ./
ENV VITE_API_BASE_URL=/api VITE_CORPUS_MAINTENANCE_ENABLED=false
RUN npm run build

FROM nginx:1.30.6-alpine@sha256:901e593c95dc85f5a729f5765516321366ef4ac401821431d408897e95287d0a AS runtime
COPY infra/docker/nginx.conf /etc/nginx/nginx.conf
COPY --from=build /build/dist/ /srv/academia/
USER 101:101
EXPOSE 8080
HEALTHCHECK --interval=15s --timeout=4s --start-period=5s \
    CMD ["wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/index.html"]
ENTRYPOINT ["nginx", "-g", "daemon off;"]
CMD []
