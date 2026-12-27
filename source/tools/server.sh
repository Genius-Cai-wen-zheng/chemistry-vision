#!/bin/bash
set -e
(cd server; gofmt -w *.go
 go build -trimpath -buildvcs=false -o ../work/chemview .
 CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build -buildvcs=false -trimpath -ldflags '-s -w' -o ../dist/chemview.exe .)
