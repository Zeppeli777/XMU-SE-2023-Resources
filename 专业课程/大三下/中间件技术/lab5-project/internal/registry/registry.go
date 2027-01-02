package registry

import (
	"encoding/json"
	"fmt"
	"slices"
	"sync"
	"time"
)

type Instance struct {
	ID            string         `json:"id"`
	Service       string         `json:"service"`
	Host          string         `json:"host"`
	Port          int            `json:"port"`
	Meta          map[string]any `json:"meta,omitempty"`
	RegisteredAt  int64          `json:"registeredAt"`
	LastHeartbeat int64          `json:"lastHeartbeat"`
	LeaseDeadline int64          `json:"leaseDeadline"`
}

type ServiceView struct {
	Name      string     `json:"name"`
	Instances []Instance `json:"instances"`
}

type Snapshot struct {
	Services []ServiceView `json:"services"`
}

type Registry struct {
	mu            sync.RWMutex
	services      map[string]map[string]*Instance
	leaseDuration time.Duration
	stopCh        chan struct{}
}

func New(leaseDuration, sweepInterval time.Duration) *Registry {
	r := &Registry{
		services:      map[string]map[string]*Instance{},
		leaseDuration: leaseDuration,
		stopCh:        make(chan struct{}),
	}
	go r.startSweeper(sweepInterval)
	return r
}

func (r *Registry) Close() {
	close(r.stopCh)
}

func (r *Registry) Register(service, host string, port int, metaJSON string) (Instance, error) {
	r.mu.Lock()
	defer r.mu.Unlock()

	meta := map[string]any{}
	if stringsTrim(metaJSON) != "" {
		if err := json.Unmarshal([]byte(metaJSON), &meta); err != nil {
			return Instance{}, fmt.Errorf("invalid meta json: %w", err)
		}
	}

	instance := Instance{
		ID:            fmt.Sprintf("%s-%d", service, time.Now().UnixNano()),
		Service:       service,
		Host:          host,
		Port:          port,
		Meta:          meta,
		RegisteredAt:  time.Now().UnixMilli(),
		LastHeartbeat: time.Now().UnixMilli(),
		LeaseDeadline: time.Now().Add(r.leaseDuration).UnixMilli(),
	}

	if r.services[service] == nil {
		r.services[service] = map[string]*Instance{}
	}
	r.services[service][instance.ID] = &instance
	return instance, nil
}

func (r *Registry) Heartbeat(instanceID string) bool {
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, instances := range r.services {
		if inst, ok := instances[instanceID]; ok {
			inst.LastHeartbeat = time.Now().UnixMilli()
			inst.LeaseDeadline = time.Now().Add(r.leaseDuration).UnixMilli()
			return true
		}
	}
	return false
}

func (r *Registry) Deregister(instanceID string) bool {
	r.mu.Lock()
	defer r.mu.Unlock()
	for service, instances := range r.services {
		if _, ok := instances[instanceID]; ok {
			delete(instances, instanceID)
			if len(instances) == 0 {
				delete(r.services, service)
			}
			return true
		}
	}
	return false
}

func (r *Registry) Discover(service string) []Instance {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.removeExpiredLocked()

	instances := r.services[service]
	result := make([]Instance, 0, len(instances))
	for _, inst := range instances {
		result = append(result, *inst)
	}
	slices.SortFunc(result, func(a, b Instance) int { return compareStrings(a.ID, b.ID) })
	return result
}

func (r *Registry) Snapshot() Snapshot {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.removeExpiredLocked()

	serviceNames := make([]string, 0, len(r.services))
	for name := range r.services {
		serviceNames = append(serviceNames, name)
	}
	slices.Sort(serviceNames)

	services := make([]ServiceView, 0, len(serviceNames))
	for _, name := range serviceNames {
		instances := make([]Instance, 0, len(r.services[name]))
		for _, inst := range r.services[name] {
			instances = append(instances, *inst)
		}
		slices.SortFunc(instances, func(a, b Instance) int { return compareStrings(a.ID, b.ID) })
		services = append(services, ServiceView{Name: name, Instances: instances})
	}

	return Snapshot{Services: services}
}

func (r *Registry) startSweeper(interval time.Duration) {
	ticker := time.NewTicker(interval)
	defer ticker.Stop()
	for {
		select {
		case <-ticker.C:
			r.mu.Lock()
			r.removeExpiredLocked()
			r.mu.Unlock()
		case <-r.stopCh:
			return
		}
	}
}

func (r *Registry) removeExpiredLocked() {
	now := time.Now().UnixMilli()
	for service, instances := range r.services {
		for id, inst := range instances {
			if inst.LeaseDeadline <= now {
				delete(instances, id)
			}
		}
		if len(instances) == 0 {
			delete(r.services, service)
		}
	}
}

func stringsTrim(s string) string {
	var out []rune
	for _, r := range s {
		if r != ' ' && r != '\n' && r != '\t' && r != '\r' {
			out = append(out, r)
		}
	}
	return string(out)
}

func compareStrings(a, b string) int {
	switch {
	case a < b:
		return -1
	case a > b:
		return 1
	default:
		return 0
	}
}
