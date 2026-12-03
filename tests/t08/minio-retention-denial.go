package main

import (
	"context"
	"fmt"
	"os"
	"strings"
	"time"

	"github.com/minio/minio-go/v7"
	"github.com/minio/minio-go/v7/pkg/credentials"
)

func client(access, secret string) *minio.Client {
	c, err := minio.New("minio:9000", &minio.Options{
		Creds:  credentials.NewStaticV4(access, secret, ""),
		Region: "us-east-1",
		Secure: false,
	})
	if err != nil {
		panic(err)
	}
	return c
}

func main() {
	ctx := context.Background()
	evidence := client(os.Getenv("MINIO_EVIDENCIAS_ACCESS_KEY"), os.Getenv("MINIO_EVIDENCIAS_SECRET_KEY"))
	body := "synthetic retention permission probe"
	info, err := evidence.PutObject(ctx, "argos-evidence", "t08/retention-probe", strings.NewReader(body), int64(len(body)), minio.PutObjectOptions{})
	if err != nil || info.VersionID == "" {
		fmt.Fprintf(os.Stderr, "FAIL: put synthetic evidence: %v\n", err)
		os.Exit(1)
	}

	mode := minio.Governance
	until := time.Now().Add(365 * 24 * time.Hour)
	identities := []struct{ name, access, secret string }{
		{"API", os.Getenv("MINIO_API_ACCESS_KEY"), os.Getenv("MINIO_API_SECRET_KEY")},
		{"Evidencias", os.Getenv("MINIO_EVIDENCIAS_ACCESS_KEY"), os.Getenv("MINIO_EVIDENCIAS_SECRET_KEY")},
		{"Relatorios", os.Getenv("MINIO_RELATORIOS_ACCESS_KEY"), os.Getenv("MINIO_RELATORIOS_SECRET_KEY")},
	}
	for _, identity := range identities {
		err = client(identity.access, identity.secret).PutObjectRetention(ctx, "argos-evidence", "t08/retention-probe", minio.PutObjectRetentionOptions{
			Mode: &mode, RetainUntilDate: &until, VersionID: info.VersionID,
		})
		if err == nil || minio.ToErrorResponse(err).Code != "AccessDenied" {
			fmt.Fprintf(os.Stderr, "FAIL: %s PutObjectRetention: expected AccessDenied, got %v\n", identity.name, err)
			os.Exit(1)
		}
		fmt.Printf("PASS: %s PutObjectRetention returned AccessDenied\n", identity.name)
	}
}
