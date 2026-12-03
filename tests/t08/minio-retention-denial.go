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
	info, err := evidence.PutObject(ctx, "argos-evidence", "sessoes/teste/retention-probe", strings.NewReader(body), int64(len(body)), minio.PutObjectOptions{})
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
		err = client(identity.access, identity.secret).PutObjectRetention(ctx, "argos-evidence", "sessoes/teste/retention-probe", minio.PutObjectRetentionOptions{
			Mode: &mode, RetainUntilDate: &until, VersionID: info.VersionID,
		})
		if err == nil || minio.ToErrorResponse(err).Code != "AccessDenied" {
			fmt.Fprintf(os.Stderr, "FAIL: %s PutObjectRetention: expected AccessDenied, got %v\n", identity.name, err)
			os.Exit(1)
		}
		fmt.Printf("PASS: %s PutObjectRetention returned AccessDenied\n", identity.name)
	}
	runS3Security()
}

func denied(name string, err error) {
	if err == nil || minio.ToErrorResponse(err).Code != "AccessDenied" {
		panic(fmt.Sprintf("%s: expected AccessDenied, got %v", name, err))
	}
	fmt.Println("PASS: " + name + " AccessDenied")
}
func checked(err error) {
	if err != nil {
		panic(err)
	}
}

func runS3Security() {
	ctx := context.Background()
	root := client(os.Getenv("MINIO_ROOT_USER"), os.Getenv("MINIO_ROOT_PASSWORD"))
	rootCore := minio.Core{Client: root}
	identities := []struct{ name, access, secret, bucket, prefix string }{
		{"API", os.Getenv("MINIO_API_ACCESS_KEY"), os.Getenv("MINIO_API_SECRET_KEY"), "", ""},
		{"Evidencias", os.Getenv("MINIO_EVIDENCIAS_ACCESS_KEY"), os.Getenv("MINIO_EVIDENCIAS_SECRET_KEY"), "argos-evidence", "sessoes/"},
		{"Relatorios", os.Getenv("MINIO_RELATORIOS_ACCESS_KEY"), os.Getenv("MINIO_RELATORIOS_SECRET_KEY"), "argos-relatorios", "relatorios/"},
	}
	body := "synthetic multipart and retention probe"
	for _, bucket := range []string{"argos-evidence", "argos-relatorios"} {
		prefix := "sessoes/"
		if bucket == "argos-relatorios" {
			prefix = "relatorios/"
		}
		key := prefix + "teste/s3-security"
		info, err := root.PutObject(ctx, bucket, key, strings.NewReader(body), int64(len(body)), minio.PutObjectOptions{})
		checked(err)
		for _, identity := range identities {
			c := client(identity.access, identity.secret)
			mode := minio.Governance
			until := time.Now().Add(365 * 24 * time.Hour)
			denied(identity.name+" retention "+bucket, c.PutObjectRetention(ctx, bucket, key, minio.PutObjectRetentionOptions{Mode: &mode, RetainUntilDate: &until, VersionID: info.VersionID}))
			denied(identity.name+" bypass delete version "+bucket, c.RemoveObject(ctx, bucket, key, minio.RemoveObjectOptions{VersionID: info.VersionID, GovernanceBypass: true}))
			denied(identity.name+" delete version "+bucket, c.RemoveObject(ctx, bucket, key, minio.RemoveObjectOptions{VersionID: info.VersionID}))
			denied(identity.name+" bucket policy administration "+bucket, c.SetBucketPolicy(ctx, bucket, ""))
		}
	}
	for _, identity := range identities[1:] {
		core := minio.Core{Client: client(identity.access, identity.secret)}
		key := identity.prefix + "teste/multipart"
		id, err := core.NewMultipartUpload(ctx, identity.bucket, key, minio.PutObjectOptions{})
		checked(err)
		part, err := core.PutObjectPart(ctx, identity.bucket, key, id, 1, strings.NewReader(body), int64(len(body)), minio.PutObjectPartOptions{})
		checked(err)
		// No auxiliary list/abort permission is needed for this direct create/put/complete flow.
		_, err = core.ListObjectParts(ctx, identity.bucket, key, id, 0, 100)
		denied(identity.name+" multipart list (not granted)", err)
		denied(identity.name+" multipart abort (not granted)", core.AbortMultipartUpload(ctx, identity.bucket, key, id))
		info, err := core.CompleteMultipartUpload(ctx, identity.bucket, key, id, []minio.CompletePart{{PartNumber: 1, ETag: part.ETag}}, minio.PutObjectOptions{})
		checked(err)
		stat, err := root.StatObject(ctx, identity.bucket, key, minio.StatObjectOptions{VersionID: info.VersionID})
		checked(err)
		until, err := time.Parse(time.RFC3339, stat.Metadata.Get("X-Amz-Object-Lock-Retain-Until-Date"))
		checked(err)
		if stat.Metadata.Get("X-Amz-Object-Lock-Mode") != "GOVERNANCE" || until.Truncate(time.Second).Sub(stat.LastModified.Truncate(time.Second)) != 180*24*time.Hour {
			panic(fmt.Sprintf("multipart retention mismatch: mode=%s until=%s modified=%s", stat.Metadata.Get("X-Amz-Object-Lock-Mode"), until, stat.LastModified))
		}
		fmt.Println("PASS: " + identity.name + " multipart create/put/complete inside prefix, GOVERNANCE 180d")
		for _, outside := range []string{"multipart-root", "outros/multipart", strings.TrimSuffix(identity.prefix, "/") + "-invalido/multipart"} {
			_, err = core.NewMultipartUpload(ctx, identity.bucket, outside, minio.PutObjectOptions{})
			denied(identity.name+" multipart initiate "+outside, err)
			// Root owns these synthetic uploads, proving denial isn't just NoSuchUpload.
			id, err = rootCore.NewMultipartUpload(ctx, identity.bucket, outside, minio.PutObjectOptions{})
			checked(err)
			_, err = core.PutObjectPart(ctx, identity.bucket, outside, id, 1, strings.NewReader(body), int64(len(body)), minio.PutObjectPartOptions{})
			denied(identity.name+" multipart put part "+outside, err)
			part, err = rootCore.PutObjectPart(ctx, identity.bucket, outside, id, 1, strings.NewReader(body), int64(len(body)), minio.PutObjectPartOptions{})
			checked(err)
			_, err = core.CompleteMultipartUpload(ctx, identity.bucket, outside, id, []minio.CompletePart{{PartNumber: 1, ETag: part.ETag}}, minio.PutObjectOptions{})
			denied(identity.name+" multipart complete "+outside, err)
			_, err = core.ListObjectParts(ctx, identity.bucket, outside, id, 0, 100)
			denied(identity.name+" multipart list "+outside, err)
			denied(identity.name+" multipart abort "+outside, core.AbortMultipartUpload(ctx, identity.bucket, outside, id))
			checked(rootCore.AbortMultipartUpload(ctx, identity.bucket, outside, id))
		}
	}
}
