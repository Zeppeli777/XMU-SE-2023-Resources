package assignment

import (
	"archive/zip"
	"bytes"
	"encoding/xml"
	"fmt"
	"html"
	"io"
	"os"
	"path/filepath"
	"strings"
)

type ParsedInput struct {
	SourceType     string
	SourceLocation string
	Requirement    string
	SourceContent  string
}

func Parse(raw string) (ParsedInput, error) {
	trimmed := strings.TrimSpace(raw)
	if trimmed == "" {
		return ParsedInput{}, fmt.Errorf("assignment requirement is empty")
	}

	if looksLikeExistingFile(trimmed) {
		content, err := ReadFile(trimmed)
		if err != nil {
			return ParsedInput{}, err
		}
		return ParsedInput{
			SourceType:     "file",
			SourceLocation: trimmed,
			Requirement:    content,
			SourceContent:  content,
		}, nil
	}

	parsed := ParsedInput{
		SourceType:     "text",
		SourceLocation: "-",
		Requirement:    trimmed,
		SourceContent:  trimmed,
	}

	var (
		sourceSpec     string
		requirementSet bool
	)

	for _, part := range splitSourceParts(raw) {
		key, value, ok := splitKV(part)
		if !ok {
			continue
		}

		switch normalizeToken(key) {
		case "source", "来源":
			sourceSpec = value
		case "requirement", "要求":
			parsed.Requirement = value
			requirementSet = true
		}
	}

	if sourceSpec == "" {
		return parsed, nil
	}

	sourceType, sourceLocation, sourceContent, err := resolveSource(sourceSpec)
	if err != nil {
		return ParsedInput{}, err
	}

	parsed.SourceType = sourceType
	parsed.SourceLocation = sourceLocation
	parsed.SourceContent = sourceContent
	if !requirementSet && strings.TrimSpace(sourceContent) != "" {
		parsed.Requirement = sourceContent
	}
	return parsed, nil
}

type FilePreview struct {
	Path         string `json:"path"`
	FileName     string `json:"fileName"`
	SourceType   string `json:"sourceType"`
	ExtractedText string `json:"extractedText"`
	Preview       string `json:"preview"`
	Warning       string `json:"warning,omitempty"`
}

func PreviewFile(path string) (FilePreview, error) {
	content, err := ReadFile(path)
	if err != nil {
		return FilePreview{}, err
	}

	preview := strings.TrimSpace(content)
	if len([]rune(preview)) > 240 {
		preview = string([]rune(preview)[:240]) + "..."
	}

	warning := ""
	if strings.Contains(content, "Legacy .doc") {
		warning = content
	}

	return FilePreview{
		Path:          path,
		FileName:      filepath.Base(path),
		SourceType:    detectSourceType(path),
		ExtractedText: content,
		Preview:       preview,
		Warning:       warning,
	}, nil
}

func ReadFile(path string) (string, error) {
	switch strings.ToLower(filepath.Ext(path)) {
	case ".txt", ".md", ".markdown", ".json", ".yaml", ".yml", ".csv", ".log", ".go", ".ts", ".tsx", ".js", ".jsx":
		return readPlainFile(path)
	case ".docx":
		return readDOCX(path)
	case ".pdf":
		return fmt.Sprintf("PDF uploaded at %s. Text extraction is not enabled in the Go backend yet; please add a short requirement summary if the PDF content is important.", path), nil
	case ".doc":
		return fmt.Sprintf("Legacy .doc file uploaded at %s. Convert it to .docx or paste the requirement text for full extraction.", path), nil
	default:
		return readPlainFile(path)
	}
}

func splitSourceParts(raw string) []string {
	return strings.FieldsFunc(raw, func(r rune) bool {
		return r == ';' || r == '\n'
	})
}

func splitKV(part string) (string, string, bool) {
	chunks := strings.SplitN(strings.TrimSpace(part), ":", 2)
	if len(chunks) != 2 {
		return "", "", false
	}
	key := strings.TrimSpace(chunks[0])
	value := strings.TrimSpace(chunks[1])
	if key == "" || value == "" {
		return "", "", false
	}
	return key, value, true
}

func normalizeToken(value string) string {
	return strings.ToLower(strings.TrimSpace(value))
}

func resolveSource(spec string) (sourceType string, sourceLocation string, sourceContent string, err error) {
	trimmed := strings.TrimSpace(spec)
	lower := strings.ToLower(trimmed)

	switch {
	case hasSourcePrefix(lower, "file=") || strings.HasPrefix(trimmed, "文件="):
		sourceLocation = afterEquals(trimmed)
		sourceContent, err = ReadFile(sourceLocation)
		return "file", sourceLocation, sourceContent, err
	case hasSourcePrefix(lower, "url="), hasSourcePrefix(lower, "website="), strings.HasPrefix(trimmed, "网站="):
		return "web", afterEquals(trimmed), "", nil
	case hasSourcePrefix(lower, "text="):
		sourceContent = afterEquals(trimmed)
		return "text", "inline", sourceContent, nil
	default:
		return "local", trimmed, "", nil
	}
}

func hasSourcePrefix(value string, prefix string) bool {
	return strings.HasPrefix(value, prefix)
}

func afterEquals(value string) string {
	parts := strings.SplitN(value, "=", 2)
	if len(parts) != 2 {
		return strings.TrimSpace(value)
	}
	return strings.TrimSpace(parts[1])
}

func looksLikeExistingFile(value string) bool {
	if strings.Contains(value, "\n") || strings.Contains(value, ";") {
		return false
	}
	info, err := os.Stat(value)
	return err == nil && !info.IsDir()
}

func detectSourceType(path string) string {
	switch strings.ToLower(filepath.Ext(path)) {
	case ".doc", ".docx":
		return "document"
	case ".pdf":
		return "pdf"
	default:
		return "text"
	}
}

func readPlainFile(path string) (string, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return "", fmt.Errorf("read assignment file: %w", err)
	}
	return strings.TrimSpace(string(bytes.Runes(data))), nil
}

func readDOCX(path string) (string, error) {
	reader, err := zip.OpenReader(path)
	if err != nil {
		return "", fmt.Errorf("open docx: %w", err)
	}
	defer reader.Close()

	for _, file := range reader.File {
		if file.Name != "word/document.xml" {
			continue
		}

		rc, err := file.Open()
		if err != nil {
			return "", fmt.Errorf("open document.xml: %w", err)
		}
		defer rc.Close()

		decoder := xml.NewDecoder(rc)
		var builder strings.Builder
		for {
			token, tokenErr := decoder.Token()
			if tokenErr != nil {
				if tokenErr == io.EOF {
					break
				}
				return "", fmt.Errorf("parse docx xml: %w", tokenErr)
			}

			switch value := token.(type) {
			case xml.StartElement:
				switch value.Name.Local {
				case "p":
					if builder.Len() > 0 {
						builder.WriteString("\n")
					}
				case "tab":
					builder.WriteString("\t")
				case "br":
					builder.WriteString("\n")
				}
			case xml.CharData:
				text := strings.TrimSpace(html.UnescapeString(string(value)))
				if text == "" {
					continue
				}
				if builder.Len() > 0 && !endsWithWhitespace(builder.String()) {
					builder.WriteString(" ")
				}
				builder.WriteString(text)
			}
		}
		return strings.TrimSpace(builder.String()), nil
	}

	return "", fmt.Errorf("word/document.xml not found in %s", path)
}

func endsWithWhitespace(value string) bool {
	if value == "" {
		return false
	}
	runes := []rune(value)
	last := runes[len(runes)-1]
	return last == ' ' || last == '\n' || last == '\t'
}
