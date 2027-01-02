BINDIR := bin

.PHONY: build test clean

build:
	@mkdir -p $(BINDIR)
	@go build -o $(BINDIR)/kvserver ./cmd/kvserver
	@go build -o $(BINDIR)/kvcli ./cmd/kvcli

test:
	@go test ./...

clean:
	@rm -rf $(BINDIR)
