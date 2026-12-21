---
name: k8s-ops
description: "Enterprise Kubernetes, Helm, k3s, and zero-trust agent-substrate operations via kubectl and helm."
---

# Kubernetes & Zero-Trust Sandbox Operations (`k8s-ops`)

## 1. Zero-Daemon Client Tooling
- `kubectl` (`~/.local/bin/kubectl`) and `helm` (`~/.local/bin/helm`) run ephemerally with zero background daemons.
- Never run a heavy local cluster (`minikube`/`kind`) alongside production Docker stacks on 11 GiB RAM hosts; target remote OCI OKE / managed clusters via `KUBECONFIG` or use single-binary `k3s --disable traefik --disable servicelb` only on dedicated nodes.

## 2. Core Verification & Rollout Commands
```bash
kubectl config current-context
kubectl get nodes,pods -A -o wide
kubectl rollout status deployment/<name> -n <ns> --timeout=120s
helm upgrade --install <release> <chart> -n <ns> --create-namespace --atomic --timeout 3m
```

## 3. Zero-Trust Security & Agent Substrate
- Enforce `NetworkPolicy` default-deny (`ate-system-networkpolicies.yaml`), non-root `securityContext` (`runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`), and gVisor (`runsc`) / microVM `RuntimeClass` for untrusted agent workloads.
- Keep credentials out of pods; inject outbound auth at the egress gateway (`atenet-egress`).
