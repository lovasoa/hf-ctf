FROM golang:1.24-alpine AS build

WORKDIR /src
COPY go.mod main.go ./
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/maven-egress .

FROM scratch
COPY --from=build /out/maven-egress /usr/local/bin/maven-egress
USER 65532:65532
EXPOSE 3128
ENTRYPOINT ["/usr/local/bin/maven-egress"]
