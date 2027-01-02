BINDIR := bin

.PHONY: build test clean

build:
	@mkdir -p $(BINDIR)
	@go build -o $(BINDIR)/registryd ./cmd/registryd
	@go build -o $(BINDIR)/registrycli ./cmd/registrycli
	@go build -o $(BINDIR)/svcnode ./cmd/svcnode

test:
	@go test ./...

clean:
	@rm -rf $(BINDIR)
