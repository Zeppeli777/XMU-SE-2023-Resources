package store

import (
	"encoding/json"
	"errors"
	"os"
	"slices"
	"sync"
	"time"
)

type Entry struct {
	Value     string `json:"value"`
	ExpiresAt int64  `json:"expiresAt,omitempty"`
}

type Snapshot struct {
	SavedAt int64            `json:"savedAt"`
	Items   map[string]Entry `json:"items"`
}

type Stats struct {
	KeyCount          int      `json:"keyCount"`
	ExpiringKeyCount  int      `json:"expiringKeyCount"`
	Keys              []string `json:"keys"`
	SnapshotPath      string   `json:"snapshotPath"`
	LastSnapshotAt    int64    `json:"lastSnapshotAt"`
	RecentCommandHint string   `json:"recentCommandHint,omitempty"`
}

type Store struct {
	mu             sync.RWMutex
	items          map[string]Entry
	snapshotPath   string
	lastSnapshotAt int64
	stopCh         chan struct{}
}

func NewStore(snapshotPath string, cleanupInterval time.Duration) (*Store, error) {
	s := &Store{
		items:        map[string]Entry{},
		snapshotPath: snapshotPath,
		stopCh:       make(chan struct{}),
	}
	if err := s.loadSnapshot(); err != nil {
		return nil, err
	}
	go s.startJanitor(cleanupInterval)
	return s, nil
}

func (s *Store) Close() error {
	close(s.stopCh)
	return s.Save()
}

func (s *Store) Set(key, value string, ttl time.Duration) {
	s.mu.Lock()
	defer s.mu.Unlock()

	entry := Entry{Value: value}
	if ttl > 0 {
		entry.ExpiresAt = time.Now().Add(ttl).UnixMilli()
	}
	s.items[key] = entry
}

func (s *Store) Get(key string) (string, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()

	entry, ok := s.items[key]
	if !ok {
		return "", false
	}
	if isExpired(entry) {
		delete(s.items, key)
		return "", false
	}
	return entry.Value, true
}

func (s *Store) Delete(key string) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	_, ok := s.items[key]
	delete(s.items, key)
	return ok
}

func (s *Store) Expire(key string, ttl time.Duration) bool {
	s.mu.Lock()
	defer s.mu.Unlock()

	entry, ok := s.items[key]
	if !ok || isExpired(entry) {
		delete(s.items, key)
		return false
	}
	entry.ExpiresAt = time.Now().Add(ttl).UnixMilli()
	s.items[key] = entry
	return true
}

func (s *Store) Keys() []string {
	s.mu.Lock()
	defer s.mu.Unlock()

	s.removeExpiredLocked()
	keys := make([]string, 0, len(s.items))
	for key := range s.items {
		keys = append(keys, key)
	}
	slices.Sort(keys)
	return keys
}

func (s *Store) Save() error {
	s.mu.RLock()
	defer s.mu.RUnlock()

	snapshot := Snapshot{
		SavedAt: time.Now().UnixMilli(),
		Items:   map[string]Entry{},
	}
	for key, entry := range s.items {
		if isExpired(entry) {
			continue
		}
		snapshot.Items[key] = entry
	}

	file, err := os.Create(s.snapshotPath)
	if err != nil {
		return err
	}
	defer file.Close()

	encoder := json.NewEncoder(file)
	encoder.SetIndent("", "  ")
	if err := encoder.Encode(snapshot); err != nil {
		return err
	}

	s.lastSnapshotAt = snapshot.SavedAt
	return nil
}

func (s *Store) Stats() Stats {
	s.mu.Lock()
	defer s.mu.Unlock()

	s.removeExpiredLocked()

	keys := make([]string, 0, len(s.items))
	expiring := 0
	for key, entry := range s.items {
		keys = append(keys, key)
		if entry.ExpiresAt > 0 {
			expiring++
		}
	}
	slices.Sort(keys)

	return Stats{
		KeyCount:         len(s.items),
		ExpiringKeyCount: expiring,
		Keys:             keys,
		SnapshotPath:     s.snapshotPath,
		LastSnapshotAt:   s.lastSnapshotAt,
	}
}

func (s *Store) loadSnapshot() error {
	file, err := os.Open(s.snapshotPath)
	if err != nil {
		if errors.Is(err, os.ErrNotExist) {
			return nil
		}
		return err
	}
	defer file.Close()

	var snapshot Snapshot
	if err := json.NewDecoder(file).Decode(&snapshot); err != nil {
		return err
	}

	now := time.Now().UnixMilli()
	for key, entry := range snapshot.Items {
		if entry.ExpiresAt > 0 && entry.ExpiresAt <= now {
			continue
		}
		s.items[key] = entry
	}
	s.lastSnapshotAt = snapshot.SavedAt
	return nil
}

func (s *Store) startJanitor(interval time.Duration) {
	ticker := time.NewTicker(interval)
	defer ticker.Stop()

	for {
		select {
		case <-ticker.C:
			s.mu.Lock()
			s.removeExpiredLocked()
			s.mu.Unlock()
		case <-s.stopCh:
			return
		}
	}
}

func (s *Store) removeExpiredLocked() {
	for key, entry := range s.items {
		if isExpired(entry) {
			delete(s.items, key)
		}
	}
}

func isExpired(entry Entry) bool {
	return entry.ExpiresAt > 0 && entry.ExpiresAt <= time.Now().UnixMilli()
}
