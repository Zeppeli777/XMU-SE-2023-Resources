BINDIR := bin

.PHONY: build test clean

build:
	@mkdir -p $(BINDIR)
	@go build -o $(BINDIR)/workflowd ./cmd/workflowd

test:
	@go test ./...

clean:
	@rm -rf $(BINDIR)
