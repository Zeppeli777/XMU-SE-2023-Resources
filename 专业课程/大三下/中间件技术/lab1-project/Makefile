BINDIR := bin

.PHONY: deps build clean

deps:
	@test -f go.mod || go mod init lab1-project
	@go get github.com/rabbitmq/amqp091-go
	@go mod tidy

build: deps
	@mkdir -p $(BINDIR)
	@go build -o $(BINDIR)/chat_node chat_node.go
	@go build -o $(BINDIR)/watchdog watchdog.go

clean:
	@rm -rf $(BINDIR)
