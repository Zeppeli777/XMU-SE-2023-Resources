package memory

type Transcript struct {
	Entries []string
}

func (t *Transcript) Add(entry string) {
	t.Entries = append(t.Entries, entry)
}
