package main

import (
	"context"
	"fmt"
	"net/url"
	"os"
	"strings"
	"time"

	amqp "github.com/rabbitmq/amqp091-go"
)

var confirmations = map[*amqp.Channel]<-chan amqp.Confirmation{}

var mainQueues = []string{"api.eventos.processar", "api.evidencias.recebidas", "api.relatorios.gerar", "api.relatorios.concluidos"}

func require(ok bool, format string, args ...any) {
	if !ok {
		panic(fmt.Sprintf(format, args...))
	}
}
func must(err error) {
	if err != nil {
		panic(err)
	}
}
func adminChannel() (*amqp.Connection, *amqp.Channel) {
	uri := (&url.URL{Scheme: "amqp", Host: "rabbitmq:5672", Path: "/", User: url.UserPassword(os.Getenv("RABBITMQ_DEFAULT_USER"), os.Getenv("RABBITMQ_DEFAULT_PASS"))}).String()
	c, err := amqp.Dial(uri)
	must(err)
	ch, err := c.Channel()
	must(err)
	must(ch.Confirm(false))
	confirmations[ch] = ch.NotifyPublish(make(chan amqp.Confirmation, 1))
	return c, ch
}
func send(ch *amqp.Channel, queue, body string) {
	confirms := confirmations[ch]
	must(ch.PublishWithContext(context.Background(), "", queue, true, false, amqp.Publishing{DeliveryMode: amqp.Persistent, MessageId: body, Body: []byte(body)}))
	select {
	case c := <-confirms:
		require(c.Ack, "publish nack for %s", queue)
	case <-time.After(5 * time.Second):
		panic("publisher confirm timeout")
	}
}
func receive(ch *amqp.Channel, queue string) amqp.Delivery {
	// basic.get with autoAck=false uses real manual AMQP acknowledgements and
	// reproduces the broker's requeue semantics without management API side effects.
	until := time.Now().Add(5 * time.Second)
	for time.Now().Before(until) {
		d, ok, err := ch.Get(queue, false)
		must(err)
		if ok {
			return d
		}
		time.Sleep(25 * time.Millisecond)
	}
	panic("message not received from " + queue)
}
func empty(ch *amqp.Channel, queue string) {
	// Observe a bounded quiet period, so asynchronous dead lettering cannot hide
	// an unexpected fourth delivery or a message routed to the wrong DLQ.
	until := time.Now().Add(300 * time.Millisecond)
	for time.Now().Before(until) {
		_, ok, err := ch.Get(queue, false)
		must(err)
		require(!ok, "unexpected delivery from %s", queue)
		time.Sleep(25 * time.Millisecond)
	}
}
func count(d amqp.Delivery) int64 {
	value, exists := d.Headers["x-delivery-count"]
	if !exists {
		return 0
	}
	switch n := value.(type) {
	case int64:
		return n
	case int32:
		return int64(n)
	case int:
		return int64(n)
	default:
		panic(fmt.Sprintf("unexpected delivery counter %T: %v", value, value))
	}
}
func death(ch *amqp.Channel, queue, body, reason string) {
	d := receive(ch, queue+".dlq")
	require(string(d.Body) == body, "wrong dead letter body: %s", d.Body)
	deaths, ok := d.Headers["x-death"].([]interface{})
	require(ok && len(deaths) > 0, "missing x-death: %v", d.Headers)
	entry, ok := deaths[0].(amqp.Table)
	require(ok && entry["reason"] == reason && entry["queue"] == queue, "wrong dead letter metadata: %v", deaths)
	must(d.Ack(false))
	fmt.Printf("PASS: %s -> %s.dlq x-death.reason=%s\n", queue, queue, reason)
}
func noDeadLetters(ch *amqp.Channel) {
	for _, q := range mainQueues {
		empty(ch, q+".dlq")
	}
}
func runQuorumTests() {
	c, ch := adminChannel()
	defer c.Close()
	defer ch.Close()
	phase := os.Getenv("T08_RABBITMQ_PHASE")
	if phase == "recover" {
		for _, q := range mainQueues {
			for _, target := range []string{q, q + ".dlq"} {
				for {
					d, ok, err := ch.Get(target, false)
					must(err)
					if !ok {
						break
					}
					require(strings.HasPrefix(string(d.Body), "synthetic-t08-"), "refusing to ack unknown fixture")
					must(d.Ack(false))
				}
			}
		}
		fmt.Println("PASS: interrupted synthetic T08 fixtures acknowledged")
		return
	}
	if phase == "seed" || phase == "verify" {
		for _, q := range mainQueues {
			body := "synthetic-t08-restart-" + q
			if phase == "seed" {
				send(ch, q, body)
				send(ch, q+".dlq", body)
			} else {
				for _, target := range []string{q, q + ".dlq"} {
					d := receive(ch, target)
					require(string(d.Body) == body, "restart body mismatch")
					must(d.Ack(false))
				}
			}
		}
		fmt.Println("PASS: restart persistence phase " + phase)
		return
	}
	for _, q := range mainQueues {
		empty(ch, q)
		empty(ch, q+".dlq")
	}
	for _, q := range mainQueues {
		body := "synthetic-t08-three-failures-" + q
		send(ch, q, body)
		for attempt := int64(0); attempt < 3; attempt++ {
			d := receive(ch, q)
			require(string(d.Body) == body && count(d) == attempt, "%s attempt %d headers=%v", q, attempt+1, d.Headers)
			require(d.Redelivered == (attempt > 0), "unexpected redelivered flag")
			fmt.Printf("PASS: %s attempt=%d x-delivery-count=%d raw=%v\n", q, attempt+1, count(d), d.Headers["x-delivery-count"])
			must(d.Nack(false, true))
		}
		death(ch, q, body, "delivery_limit")
		empty(ch, q)
		noDeadLetters(ch)
		fmt.Printf("PASS: %s exactly 3 attempts, no fourth delivery or incorrect DLQ\n", q)

		body = "synthetic-t08-rejected-" + q
		send(ch, q, body)
		d := receive(ch, q)
		must(d.Reject(false))
		death(ch, q, body, "rejected")
		noDeadLetters(ch)

		for successAttempt := int64(0); successAttempt < 3; successAttempt++ {
			body = fmt.Sprintf("synthetic-t08-success-%d-%s", successAttempt+1, q)
			send(ch, q, body)
			for attempt := int64(0); attempt <= successAttempt; attempt++ {
				d = receive(ch, q)
				require(string(d.Body) == body && count(d) == attempt, "ack scenario delivery mismatch")
				if attempt == successAttempt {
					must(d.Ack(false))
				} else {
					must(d.Nack(false, true))
				}
			}
			empty(ch, q)
			noDeadLetters(ch)
			fmt.Printf("PASS: %s ack at attempt %d, no dead letter\n", q, successAttempt+1)
		}
	}
	// Comparison resources belong only to this isolated test, never application queues.
	q := "t08.delivery-limit-3"
	_, err := ch.QueueDeclare(q+".dlq", true, false, false, false, nil)
	must(err)
	_, err = ch.QueueDeclare(q, true, false, false, false, amqp.Table{"x-queue-type": "quorum", "x-delivery-limit": int32(3), "x-dead-letter-exchange": "", "x-dead-letter-routing-key": q + ".dlq"})
	must(err)
	empty(ch, q)
	empty(ch, q+".dlq")
	send(ch, q, "synthetic-t08-limit3")
	for i := int64(0); i < 4; i++ {
		d := receive(ch, q)
		require(count(d) == i, "limit3 count mismatch")
		must(d.Nack(false, true))
	}
	death(ch, q, "synthetic-t08-limit3", "delivery_limit")
	empty(ch, q)
	// The synthetic queues were checked empty above; Quorum 3.13 does not support if-unused.
	_, err = ch.QueueDelete(q, false, false, false)
	must(err)
	_, err = ch.QueueDelete(q+".dlq", false, false, false)
	must(err)
	fmt.Println("PASS: comparison delivery-limit=3 produced 4 attempts (0,1,2,3); production uses 2")
}

func drainPermissionFixtures() {
	c, ch := adminChannel()
	defer c.Close()
	defer ch.Close()
	for _, q := range mainQueues {
		for {
			d, ok, err := ch.Get(q, false)
			must(err)
			if !ok {
				break
			}
			require(string(d.Body) == "synthetic-t08-permission", "refusing to ack unknown fixture")
			must(d.Ack(false))
		}
	}
}
