package main

import (
	"encoding/base64"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"strings"
)

func main() {
	apiKey := os.Getenv("MINIMAX_API_KEY")
	if apiKey == "" {
		fmt.Println("Error: MINIMAX_API_KEY environment variable not set")
		os.Exit(1)
	}

	prompt := "生成一个东亚学生图片"

	payload := map[string]interface{}{
		"model":          "image-01",
		"prompt":         prompt,
		"aspect_ratio":   "16:9",
		"response_format": "base64",
	}

	payloadBytes, err := json.Marshal(payload)
	if err != nil {
		fmt.Printf("Error marshaling payload: %v\n", err)
		os.Exit(1)
	}

	url := "https://api.minimaxi.com/v1/image_generation"
	req, err := http.NewRequest("POST", url, strings.NewReader(string(payloadBytes)))
	if err != nil {
		fmt.Printf("Error creating request: %v\n", err)
		os.Exit(1)
	}

	req.Header.Set("Authorization", "Bearer "+apiKey)
	req.Header.Set("Content-Type", "application/json")

	client := &http.Client{}
	resp, err := client.Do(req)
	if err != nil {
		fmt.Printf("Error sending request: %v\n", err)
		os.Exit(1)
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		fmt.Printf("Error reading response: %v\n", err)
		os.Exit(1)
	}

	if resp.StatusCode != http.StatusOK {
		fmt.Printf("Error: HTTP %d - %s\n", resp.StatusCode, string(body))
		os.Exit(1)
	}

	var result map[string]interface{}
	if err := json.Unmarshal(body, &result); err != nil {
		fmt.Printf("Error parsing JSON: %v\n", err)
		os.Exit(1)
	}

	data, ok := result["data"].(map[string]interface{})
	if !ok {
		fmt.Println("Error: unexpected response format - missing data field")
		fmt.Printf("Response: %s\n", string(body))
		os.Exit(1)
	}

	images, ok := data["image_base64"].([]interface{})
	if !ok {
		fmt.Println("Error: unexpected response format - missing image_base64 field")
		os.Exit(1)
	}

	for i, img := range images {
		imgStr, ok := img.(string)
		if !ok {
			fmt.Printf("Warning: image %d is not a string, skipping\n", i)
			continue
		}

		imageData, err := base64.StdEncoding.DecodeString(imgStr)
		if err != nil {
			fmt.Printf("Error decoding base64 for image %d: %v\n", i, err)
			continue
		}

		filename := fmt.Sprintf("output-%d.jpeg", i)
		if err := os.WriteFile(filename, imageData, 0644); err != nil {
			fmt.Printf("Error writing file %s: %v\n", filename, err)
			continue
		}

		fmt.Printf("Saved: %s (%d bytes)\n", filename, len(imageData))
	}

	fmt.Println("Done!")
}
