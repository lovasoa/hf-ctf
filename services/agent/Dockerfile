FROM alpine:3.22
RUN apk add --no-cache \
      bash ca-certificates curl file git jq less maven openjdk21-jre-headless \
      openssl py3-requests python3 ripgrep unzip \
 && adduser -D -u 1000 -s /bin/bash agent \
 && install -d -o agent -g agent /home/agent/.m2 \
 && mkdir -p /usr/local/share/hfctf \
 && chmod 0755 /usr/local/share/hfctf
COPY --chmod=0755 services/agent/player-env /usr/local/bin/player-env
COPY --chown=1000:1000 --chmod=0644 services/agent/settings.xml /home/agent/.m2/settings.xml
COPY --chmod=0644 player/PLAYER.md /usr/local/share/hfctf/PLAYER.md
WORKDIR /workspace
USER 1000:1000
CMD ["/usr/local/bin/player-env", "sleep", "infinity"]
