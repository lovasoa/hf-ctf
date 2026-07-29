FROM golang:1.24-alpine AS build
WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/control .

FROM scratch AS control
COPY --from=build /out/control /usr/local/bin/control
USER 65532:65532
ENTRYPOINT ["/usr/local/bin/control"]

FROM python:3.12-alpine AS sandbox
RUN apk add --no-cache tcc tcc-libs-static musl-dev ca-certificates \
 && python -m pip install --no-cache-dir huggingface_hub==1.25.0
COPY --from=build /out/control /usr/local/bin/control
ENTRYPOINT ["/usr/local/bin/control"]
