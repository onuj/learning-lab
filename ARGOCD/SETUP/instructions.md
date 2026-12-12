# Initial setup

These steps set up a local Argo CD lab on macOS with Homebrew.

## 1. Install the tools

```bash
brew install kind kubectl argocd helm kustomize jq
brew install derailed/k9s/k9s
```

## 2. Make YAML easier to edit in vim

Add this to `~/.vimrc`:

```
autocmd FileType yaml setlocal ts=2 sts=2 sw=2 expandtab indentkeys-=0# indentkeys-=<:>
set cursorline
```

## 3. Create the cluster and install Argo CD

```bash
kind create cluster --name argo-lab
kubectl create namespace argocd
kubectl apply --server-side -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd rollout status deploy/argocd-server
```

## 4. Log in

```bash
kubectl -n argocd port-forward svc/argocd-server 8080:443 &
argocd admin initial-password -n argocd
argocd login localhost:8080 --username admin --insecure
```

The second command prints the generated admin password to use at the login prompt. `--insecure` is fine here because the server is a local lab with a self-signed certificate.
