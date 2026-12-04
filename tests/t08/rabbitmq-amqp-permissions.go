package main

import (
	"context"
	"fmt"
	"net/url"
	"os"
	"time"

	"github.com/rabbitmq/amqp091-go"
)

type operation struct {
	name     string
	username string
	password string
	allowed  bool
	invoke   func(*amqp091.Channel) error
}

func publish(exchange, routingKey string) func(*amqp091.Channel) error {
	return func(channel *amqp091.Channel) error {
		return channel.PublishWithContext(context.Background(), exchange, routingKey, false, false, amqp091.Publishing{
			DeliveryMode: amqp091.Persistent,
			Body:         []byte("synthetic-t08-permission"),
		})
	}
}

func get(queue string) func(*amqp091.Channel) error {
	return func(channel *amqp091.Channel) error {
		_, _, err := channel.Get(queue, true)
		return err
	}
}

func declare(queue string) func(*amqp091.Channel) error {
	return func(channel *amqp091.Channel) error {
		_, err := channel.QueueDeclare(queue, true, false, false, false, nil)
		return err
	}
}

func run(operation operation) error {
	uri := (&url.URL{
		Scheme: "amqp",
		User:   url.UserPassword(operation.username, operation.password),
		Host:   "rabbitmq:5672",
		Path:   "/",
	}).String()

	connection, err := amqp091.Dial(uri)
	if err != nil {
		return fmt.Errorf("connection: %w", err)
	}
	defer connection.Close()

	channel, err := connection.Channel()
	if err != nil {
		return fmt.Errorf("channel: %w", err)
	}
	defer channel.Close()

	closed := channel.NotifyClose(make(chan *amqp091.Error, 1))
	confirmed := channel.NotifyPublish(make(chan amqp091.Confirmation, 1))
	if err := channel.Confirm(false); err != nil {
		return fmt.Errorf("publisher confirms: %w", err)
	}

	err = operation.invoke(channel)
	if err != nil {
		if !operation.allowed {
			if amqpError, ok := err.(*amqp091.Error); ok && amqpError.Code == 403 {
				return nil
			}
			return fmt.Errorf("expected ACCESS_REFUSED (403), got: %w", err)
		}
		return err
	}

	if operation.allowed {
		select {
		case closeError := <-closed:
			if closeError != nil {
				return closeError
			}
			return fmt.Errorf("channel closed unexpectedly")
		case confirmation := <-confirmed:
			if !confirmation.Ack {
				return fmt.Errorf("publication was nacked")
			}
		case <-time.After(2 * time.Second):
			// basic.get is not a publish and does not issue a confirmation.
		}
		return nil
	}

	select {
	case closeError := <-closed:
		if closeError != nil && closeError.Code == 403 {
			return nil
		}
		return fmt.Errorf("expected ACCESS_REFUSED (403), got: %v", closeError)
	case <-time.After(2 * time.Second):
		return fmt.Errorf("forbidden operation was not refused")
	}
}

func main() {
	runQuorumTests()
	if os.Getenv("T08_RABBITMQ_PHASE") != "" {
		return
	}
	apiUser, apiPassword := os.Getenv("RABBITMQ_API_USER"), os.Getenv("RABBITMQ_API_PASSWORD")
	evidenceUser, evidencePassword := os.Getenv("RABBITMQ_EVIDENCIAS_USER"), os.Getenv("RABBITMQ_EVIDENCIAS_PASSWORD")
	reportUser, reportPassword := os.Getenv("RABBITMQ_RELATORIOS_USER"), os.Getenv("RABBITMQ_RELATORIOS_PASSWORD")

	operations := []operation{
		{"api publishes its events", apiUser, apiPassword, true, publish("argos.api", "api.eventos.processar")},
		{"api publishes report requests", apiUser, apiPassword, true, publish("argos.api", "api.relatorios.gerar")},
		{"api consumes events", apiUser, apiPassword, true, get("api.eventos.processar")},
		{"api consumes evidence notices", apiUser, apiPassword, true, get("api.evidencias.recebidas")},
		{"api consumes report completions", apiUser, apiPassword, true, get("api.relatorios.concluidos")},
		{"api cannot publish evidence notices", apiUser, apiPassword, false, publish("argos.evidencias", "api.evidencias.recebidas")},
		{"api cannot consume report requests", apiUser, apiPassword, false, get("api.relatorios.gerar")},
		{"api cannot declare queues", apiUser, apiPassword, false, declare("api.eventos.processar")},
		{"evidence service publishes notices", evidenceUser, evidencePassword, true, publish("argos.evidencias", "api.evidencias.recebidas")},
		{"evidence service cannot publish API events", evidenceUser, evidencePassword, false, publish("argos.api", "api.eventos.processar")},
		{"evidence service cannot consume notices", evidenceUser, evidencePassword, false, get("api.evidencias.recebidas")},
		{"reports service publishes completions", reportUser, reportPassword, true, publish("argos.relatorios", "api.relatorios.concluidos")},
		{"reports service consumes requests", reportUser, reportPassword, true, get("api.relatorios.gerar")},
		{"reports service cannot republish report requests", reportUser, reportPassword, false, publish("argos.api", "api.relatorios.gerar")},
		{"reports service cannot publish events", reportUser, reportPassword, false, publish("argos.api", "api.eventos.processar")},
		{"reports service cannot consume evidence notices", reportUser, reportPassword, false, get("api.evidencias.recebidas")},
	}

	for _, operation := range operations {
		if err := run(operation); err != nil {
			fmt.Fprintf(os.Stderr, "FAIL: %s: %v\n", operation.name, err)
			os.Exit(1)
		}
		fmt.Printf("PASS: %s\n", operation.name)
	}
	drainPermissionFixtures()
}
