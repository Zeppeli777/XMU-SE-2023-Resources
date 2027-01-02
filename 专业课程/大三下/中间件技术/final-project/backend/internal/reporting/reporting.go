package reporting

import (
	"archive/zip"
	"bytes"
	"encoding/xml"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"

	"final-project/backend/internal/runtimefs"
)

type Bundle struct {
	Directory    string `json:"directory"`
	MarkdownPath string `json:"markdownPath"`
	DocxPath     string `json:"docxPath"`
}

type paragraphSpec struct {
	Style     string
	Text      string
	Number    bool
	Bullet    bool
	Compact   bool
	PageBreak bool
	Center    bool
	SmallCaps bool
	RuleAbove bool
	KeepNext  bool
	KeepLines bool
}

func EnsureWorkflowDir(workspacePath string, workflowID string) (string, error) {
	dir := runtimefs.ReportDir(workspacePath, workflowID)
	if err := os.MkdirAll(dir, 0o755); err != nil {
		return "", fmt.Errorf("create workflow artifact dir: %w", err)
	}
	return dir, nil
}

func WriteArtifact(workspacePath string, workflowID string, fileName string, content string) (string, error) {
	if strings.TrimSpace(fileName) == "" {
		return "", fmt.Errorf("artifact file name is empty")
	}
	dir, err := EnsureWorkflowDir(workspacePath, workflowID)
	if err != nil {
		return "", err
	}
	path := filepath.Join(dir, fileName)
	if err := os.WriteFile(path, []byte(content), 0o644); err != nil {
		return "", fmt.Errorf("write artifact %s: %w", fileName, err)
	}
	return path, nil
}

func Export(workspacePath string, workflowID string, title string, markdown string) (Bundle, error) {
	if strings.TrimSpace(markdown) == "" {
		return Bundle{}, fmt.Errorf("report content is empty")
	}

	dir, err := EnsureWorkflowDir(workspacePath, workflowID)
	if err != nil {
		return Bundle{}, err
	}

	bundle := Bundle{
		Directory:    dir,
		MarkdownPath: filepath.Join(dir, "report.md"),
		DocxPath:     filepath.Join(dir, "report.docx"),
	}

	if err := os.WriteFile(bundle.MarkdownPath, []byte(markdown), 0o644); err != nil {
		return Bundle{}, fmt.Errorf("write markdown report: %w", err)
	}
	if err := writeDOCX(bundle.DocxPath, title, markdown); err != nil {
		return Bundle{}, fmt.Errorf("write docx report: %w", err)
	}
	return bundle, nil
}

func writeDOCX(path string, title string, markdown string) error {
	file, err := os.Create(path)
	if err != nil {
		return err
	}
	defer file.Close()

	writer := zip.NewWriter(file)
	defer writer.Close()

	files := map[string]string{
		"[Content_Types].xml":          contentTypesXML,
		"_rels/.rels":                  rootRelsXML,
		"docProps/app.xml":             appXML,
		"docProps/core.xml":            coreXML(title),
		"word/_rels/document.xml.rels": documentRelsXML,
		"word/styles.xml":              stylesXML,
		"word/numbering.xml":           numberingXML,
		"word/footer1.xml":             footerXML(),
		"word/document.xml":            documentXML(title, markdown),
	}

	for name, content := range files {
		entry, err := writer.Create(name)
		if err != nil {
			return err
		}
		if _, err := entry.Write([]byte(content)); err != nil {
			return err
		}
	}
	return nil
}

func documentXML(title string, markdown string) string {
	specs := buildParagraphSpecs(title, markdown)
	paragraphs := make([]string, 0, len(specs))
	for _, spec := range specs {
		paragraphs = append(paragraphs, renderParagraph(spec))
	}

	return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:wpc="http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas"
 xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"
 xmlns:o="urn:schemas-microsoft-com:office:office"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
 xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"
 xmlns:v="urn:schemas-microsoft-com:vml"
 xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:w10="urn:schemas-microsoft-com:office:word"
 xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"
 xmlns:w15="http://schemas.microsoft.com/office/word/2012/wordml"
 xmlns:wpg="http://schemas.microsoft.com/office/word/2010/wordprocessingGroup"
 xmlns:wpi="http://schemas.microsoft.com/office/word/2010/wordprocessingInk"
 xmlns:wne="http://schemas.microsoft.com/office/word/2006/wordml"
 xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"
 mc:Ignorable="w14 w15 wp14">
  <w:body>` + strings.Join(paragraphs, "") + sectionPropsXML + `</w:body>
</w:document>`
}

func buildParagraphSpecs(title string, markdown string) []paragraphSpec {
	now := time.Now().Format("2006-01-02 15:04")
	specs := []paragraphSpec{
		{Style: "CoverEyebrow", Text: "MIDDLEWARE FINAL PROJECT", Center: true, SmallCaps: true},
		{Style: "Title", Text: title, Center: true, KeepNext: true},
		{Style: "Subtitle", Text: "课程作业自动编排与报告生成系统", Center: true},
		{Style: "Meta", Text: "生成时间：" + now, Center: true},
		{Style: "Meta", Text: "交付类型：课程报告 / Markdown / DOCX", Center: true},
		{Style: "Callout", Text: "摘要：本文档由工作流运行时自动整理生成，用于呈现课程作业背景、实现思路、执行步骤、交付物与审核结论。", KeepLines: true},
		{Style: "Heading2", Text: "目录", KeepNext: true},
		{Style: "TocLine", Text: "1. Assignment Overview"},
		{Style: "TocLine", Text: "2. Overall Approach"},
		{Style: "TocLine", Text: "3. Execution Steps"},
		{Style: "TocLine", Text: "4. Outputs"},
		{Style: "TocLine", Text: "5. Review"},
		{Style: "SectionBreak", Text: "", PageBreak: true},
	}

	for _, raw := range strings.Split(markdown, "\n") {
		line := strings.TrimSpace(raw)
		if line == "" {
			continue
		}

		switch {
		case strings.HasPrefix(line, "### "):
			specs = append(specs, paragraphSpec{
				Style:     "Heading3",
				Text:      strings.TrimPrefix(line, "### "),
				KeepNext:  true,
				KeepLines: true,
			})
		case strings.HasPrefix(line, "## "):
			specs = append(specs, paragraphSpec{
				Style:     "Heading2",
				Text:      strings.TrimPrefix(line, "## "),
				RuleAbove: true,
				KeepNext:  true,
				KeepLines: true,
			})
		case strings.HasPrefix(line, "# "):
			specs = append(specs, paragraphSpec{
				Style:     "Heading1",
				Text:      strings.TrimPrefix(line, "# "),
				PageBreak: true,
				KeepNext:  true,
				KeepLines: true,
			})
		case strings.HasPrefix(line, "- "):
			specs = append(specs, paragraphSpec{
				Style:     "ListBullet",
				Text:      strings.TrimPrefix(line, "- "),
				Bullet:    true,
				Compact:   true,
				KeepLines: true,
			})
		case isListItem(line):
			specs = append(specs, paragraphSpec{
				Style:     "ListNumber",
				Text:      trimListMarker(line),
				Number:    true,
				Compact:   true,
				KeepLines: true,
			})
		default:
			specs = append(specs, paragraphSpec{
				Style:     "Body",
				Text:      line,
				KeepLines: true,
			})
		}
	}
	return specs
}

func renderParagraph(spec paragraphSpec) string {
	var builder strings.Builder
	builder.WriteString("<w:p><w:pPr>")

	if spec.Style != "" {
		builder.WriteString(`<w:pStyle w:val="` + xmlEscape(spec.Style) + `"/>`)
	}
	if spec.Center {
		builder.WriteString(`<w:jc w:val="center"/>`)
	}
	if spec.Number {
		builder.WriteString(`<w:numPr><w:ilvl w:val="0"/><w:numId w:val="2"/></w:numPr>`)
	}
	if spec.Bullet {
		builder.WriteString(`<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>`)
	}
	if spec.Style == "Body" {
		builder.WriteString(`<w:spacing w:before="0" w:after="140" w:line="360" w:lineRule="auto"/>`)
		builder.WriteString(`<w:ind w:firstLine="420"/>`)
	}
	if spec.Compact {
		builder.WriteString(`<w:spacing w:before="0" w:after="80" w:line="320" w:lineRule="auto"/>`)
	}
	if spec.RuleAbove {
		builder.WriteString(`<w:pBdr><w:top w:val="single" w:sz="8" w:space="10" w:color="CBD5E1"/></w:pBdr>`)
	}
	if spec.KeepNext {
		builder.WriteString(`<w:keepNext/>`)
	}
	if spec.KeepLines {
		builder.WriteString(`<w:keepLines/>`)
	}
	if spec.PageBreak {
		builder.WriteString(`<w:pageBreakBefore/>`)
	}

	builder.WriteString("</w:pPr>")
	builder.WriteString(textRuns(spec.Text, spec.SmallCaps))
	builder.WriteString("</w:p>")
	return builder.String()
}

func textRuns(text string, smallCaps bool) string {
	var runs []string
	for _, part := range splitInlineText(text) {
		if part == "" {
			continue
		}

		var props strings.Builder
		if smallCaps {
			props.WriteString(`<w:rPr><w:smallCaps/></w:rPr>`)
		}

		runs = append(runs, `<w:r>`+props.String()+`<w:t xml:space="preserve">`+xmlEscape(part)+`</w:t></w:r>`)
	}
	if len(runs) == 0 {
		runs = append(runs, `<w:r><w:t xml:space="preserve"></w:t></w:r>`)
	}
	return strings.Join(runs, "")
}

func splitInlineText(text string) []string {
	text = strings.ReplaceAll(text, "\t", "    ")
	text = regexp.MustCompile(`\s+`).ReplaceAllString(text, " ")
	return []string{text}
}

func isListItem(line string) bool {
	if strings.HasPrefix(line, "- ") || strings.HasPrefix(line, "* ") {
		return true
	}
	for i := 1; i <= 99; i++ {
		prefix := fmt.Sprintf("%d. ", i)
		if strings.HasPrefix(line, prefix) {
			return true
		}
	}
	return false
}

func trimListMarker(line string) string {
	line = strings.TrimPrefix(line, "- ")
	line = strings.TrimPrefix(line, "* ")
	for i := 1; i <= 99; i++ {
		prefix := fmt.Sprintf("%d. ", i)
		if strings.HasPrefix(line, prefix) {
			return strings.TrimPrefix(line, prefix)
		}
	}
	return line
}

func xmlEscape(value string) string {
	var buffer bytes.Buffer
	_ = xml.EscapeText(&buffer, []byte(value))
	return buffer.String()
}

func coreXML(title string) string {
	created := time.Now().UTC().Format(time.RFC3339)
	return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
 xmlns:dc="http://purl.org/dc/elements/1.1/"
 xmlns:dcterms="http://purl.org/dc/terms/"
 xmlns:dcmitype="http://purl.org/dc/dcmitype/"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>` + xmlEscape(title) + `</dc:title>
  <dc:creator>Codex</dc:creator>
  <cp:lastModifiedBy>Codex</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">` + created + `</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">` + created + `</dcterms:modified>
</cp:coreProperties>`
}

func footerXML() string {
	return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:p>
    <w:pPr>
      <w:tabs><w:tab w:val="right" w:pos="9360"/></w:tabs>
      <w:spacing w:before="120" w:after="0"/>
    </w:pPr>
    <w:r>
      <w:rPr><w:color w:val="64748B"/><w:sz w:val="18"/></w:rPr>
      <w:t>Middleware Final Project Report</w:t>
    </w:r>
    <w:r><w:tab/></w:r>
    <w:r>
      <w:rPr><w:color w:val="64748B"/><w:sz w:val="18"/></w:rPr>
      <w:t>Page </w:t>
    </w:r>
    <w:fldSimple w:instr=" PAGE ">
      <w:r>
        <w:rPr><w:color w:val="64748B"/><w:sz w:val="18"/></w:rPr>
        <w:t>1</w:t>
      </w:r>
    </w:fldSimple>
  </w:p>
</w:ftr>`
}

const contentTypesXML = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>`

const rootRelsXML = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>`

const documentRelsXML = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>`

const appXML = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"
 xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>Codex</Application>
</Properties>`

const numberingXML = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:abstractNum w:abstractNumId="0">
    <w:multiLevelType w:val="singleLevel"/>
    <w:lvl w:ilvl="0">
      <w:start w:val="1"/>
      <w:numFmt w:val="bullet"/>
      <w:lvlText w:val="•"/>
      <w:lvlJc w:val="left"/>
      <w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr>
      <w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/></w:rPr>
    </w:lvl>
  </w:abstractNum>
  <w:abstractNum w:abstractNumId="1">
    <w:multiLevelType w:val="singleLevel"/>
    <w:lvl w:ilvl="0">
      <w:start w:val="1"/>
      <w:numFmt w:val="decimal"/>
      <w:lvlText w:val="%1."/>
      <w:lvlJc w:val="left"/>
      <w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr>
    </w:lvl>
  </w:abstractNum>
  <w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
  <w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>
</w:numbering>`

const stylesXML = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:after="140" w:line="360" w:lineRule="auto"/></w:pPr>
    <w:rPr>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
      <w:color w:val="1E293B"/>
      <w:sz w:val="22"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="CoverEyebrow">
    <w:name w:val="Cover Eyebrow"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:jc w:val="center"/>
      <w:spacing w:before="0" w:after="220"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:color w:val="0F766E"/>
      <w:sz w:val="18"/>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:jc w:val="center"/>
      <w:spacing w:before="0" w:after="180"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:color w:val="0F172A"/>
      <w:sz w:val="36"/>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Subtitle">
    <w:name w:val="Subtitle"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:jc w:val="center"/>
      <w:spacing w:before="0" w:after="80"/>
    </w:pPr>
    <w:rPr>
      <w:color w:val="475569"/>
      <w:sz w:val="24"/>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Meta">
    <w:name w:val="Meta"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:jc w:val="center"/>
      <w:spacing w:before="0" w:after="60"/>
    </w:pPr>
    <w:rPr>
      <w:color w:val="64748B"/>
      <w:sz w:val="18"/>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Callout">
    <w:name w:val="Callout"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:spacing w:before="180" w:after="220" w:line="320" w:lineRule="auto"/>
      <w:ind w:left="220" w:right="220"/>
      <w:shd w:fill="F0FDFA"/>
      <w:pBdr>
        <w:left w:val="single" w:sz="14" w:space="14" w:color="14B8A6"/>
      </w:pBdr>
    </w:pPr>
    <w:rPr>
      <w:color w:val="134E4A"/>
      <w:sz w:val="22"/>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="TocLine">
    <w:name w:val="TOC Line"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:spacing w:before="0" w:after="80"/>
    </w:pPr>
    <w:rPr>
      <w:color w:val="334155"/>
      <w:sz w:val="21"/>
      <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="SectionBreak">
    <w:name w:val="Section Break"/>
    <w:basedOn w:val="Normal"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:spacing w:before="260" w:after="120"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:color w:val="0F766E"/>
      <w:sz w:val="32"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:spacing w:before="220" w:after="100"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:color w:val="0F172A"/>
      <w:sz w:val="28"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr>
      <w:spacing w:before="180" w:after="80"/>
    </w:pPr>
    <w:rPr>
      <w:b/>
      <w:color w:val="334155"/>
      <w:sz w:val="24"/>
    </w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Body">
    <w:name w:val="Body"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListBullet">
    <w:name w:val="List Bullet"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="ListNumber">
    <w:name w:val="List Number"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
  </w:style>
</w:styles>`

const sectionPropsXML = `<w:sectPr>
  <w:footerReference w:type="default" r:id="rId3"/>
  <w:pgSz w:w="12240" w:h="15840"/>
  <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>
</w:sectPr>`
