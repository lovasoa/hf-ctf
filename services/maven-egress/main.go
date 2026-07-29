package main

import (
	"io"
	"log"
	"net"
	"net/http"
	"time"
)

const allowedTarget = "repo.maven.apache.org:443"

func main() {
	server := &http.Server{
		Addr:              ":3128",
		Handler:           http.HandlerFunc(connect),
		ReadHeaderTimeout: 5 * time.Second,
		IdleTimeout:       30 * time.Second,
	}
	log.Printf("Maven egress proxy listening; only %s is permitted", allowedTarget)
	log.Fatal(server.ListenAndServe())
}

func connect(w http.ResponseWriter, request *http.Request) {
	if request.Method != http.MethodConnect || request.Host != allowedTarget {
		http.Error(w, "Maven Central only", http.StatusForbidden)
		return
	}

	upstream, err := net.DialTimeout("tcp", allowedTarget, 10*time.Second)
	if err != nil {
		http.Error(w, "Maven Central unavailable", http.StatusBadGateway)
		return
	}

	hijacker, ok := w.(http.Hijacker)
	if !ok {
		upstream.Close()
		http.Error(w, "CONNECT unsupported", http.StatusInternalServerError)
		return
	}
	client, _, err := hijacker.Hijack()
	if err != nil {
		upstream.Close()
		return
	}
	if _, err := client.Write([]byte("HTTP/1.1 200 Connection Established\r\n\r\n")); err != nil {
		client.Close()
		upstream.Close()
		return
	}

	go relay(client, upstream)
	go relay(upstream, client)
}

func relay(destination, source net.Conn) {
	defer destination.Close()
	defer source.Close()
	_, _ = io.Copy(destination, source)
}
