FROM alpine:3.22
RUN apk add --no-cache bash curl jq ca-certificates openssl python3 \
 && adduser -D -u 1000 -s /bin/bash agent \
 && mkdir -p /usr/local/share/hfctf \
 && chmod 0755 /usr/local/share/hfctf
COPY --chmod=0755 services/agent/player-env /usr/local/bin/player-env
COPY --chmod=0644 player/PLAYER.md /usr/local/share/hfctf/PLAYER.md
WORKDIR /workspace
USER 1000:1000
CMD ["/usr/local/bin/player-env", "sleep", "infinity"]
